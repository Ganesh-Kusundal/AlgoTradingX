#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dependency Analyzer - Check for Cyclic Dependencies
"""

import ast
import os
from pathlib import Path
from typing import Dict, Set, List, Tuple
from collections import defaultdict, deque
import logging

logger = logging.getLogger(__name__)


class DependencyAnalyzer:
    """Analyze Python module dependencies for cycles."""
    
    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir)
        self.dependencies: Dict[str, Set[str]] = defaultdict(set)
        self.modules: Set[str] = set()
    
    def analyze_file(self, file_path: Path) -> None:
        """Analyze a single Python file for imports."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content)
            module_name = self._get_module_name(file_path)
            self.modules.add(module_name)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imported_module = self._normalize_import(alias.name)
                        if imported_module and imported_module.startswith('src.'):
                            self.dependencies[module_name].add(imported_module)
                
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        imported_module = self._normalize_import(node.module)
                        if imported_module and imported_module.startswith('src.'):
                            self.dependencies[module_name].add(imported_module)
        
        except Exception as e:
            logger.warning(f"Error analyzing {file_path}: {e}")
    
    def _get_module_name(self, file_path: Path) -> str:
        """Convert file path to module name."""
        relative_path = file_path.relative_to(self.root_dir.parent)
        module_parts = list(relative_path.parts[:-1])  # Remove filename
        
        if relative_path.name != '__init__.py':
            module_parts.append(relative_path.stem)
        
        return '.'.join(module_parts)
    
    def _normalize_import(self, import_name: str) -> str:
        """Normalize import name."""
        # Handle relative imports
        if import_name.startswith('.'):
            return None  # Skip relative imports for now
        
        return import_name
    
    def find_cycles(self) -> List[List[str]]:
        """Find all cyclic dependencies using DFS."""
        cycles = []
        visited = set()
        rec_stack = set()
        path = []
        
        def dfs(module: str) -> bool:
            if module in rec_stack:
                # Found a cycle
                cycle_start = path.index(module)
                cycle = path[cycle_start:] + [module]
                cycles.append(cycle)
                return True
            
            if module in visited:
                return False
            
            visited.add(module)
            rec_stack.add(module)
            path.append(module)
            
            for dependency in self.dependencies.get(module, set()):
                if dependency in self.modules:  # Only check internal modules
                    dfs(dependency)
            
            rec_stack.remove(module)
            path.pop()
            return False
        
        for module in self.modules:
            if module not in visited:
                dfs(module)
        
        return cycles
    
    def analyze_directory(self) -> None:
        """Analyze all Python files in directory."""
        for py_file in self.root_dir.rglob('*.py'):
            if py_file.name != '__init__.py' or py_file.stat().st_size > 0:
                self.analyze_file(py_file)
    
    def get_dependency_report(self) -> Dict[str, any]:
        """Get comprehensive dependency report."""
        cycles = self.find_cycles()
        
        # Calculate metrics
        total_modules = len(self.modules)
        total_dependencies = sum(len(deps) for deps in self.dependencies.values())
        avg_dependencies = total_dependencies / total_modules if total_modules > 0 else 0
        
        # Find modules with most dependencies
        high_coupling = sorted(
            [(module, len(deps)) for module, deps in self.dependencies.items()],
            key=lambda x: x[1],
            reverse=True
        )[:10]
        
        return {
            'total_modules': total_modules,
            'total_dependencies': total_dependencies,
            'average_dependencies': avg_dependencies,
            'cycles_found': len(cycles),
            'cycles': cycles,
            'high_coupling_modules': high_coupling,
            'dependency_graph': dict(self.dependencies)
        }


def analyze_dependencies(root_dir: str) -> None:
    """Analyze dependencies and print report."""
    analyzer = DependencyAnalyzer(root_dir)
    analyzer.analyze_directory()
    report = analyzer.get_dependency_report()
    
    print(f"📊 DEPENDENCY ANALYSIS REPORT")
    print(f"=" * 50)
    print(f"Total modules: {report['total_modules']}")
    print(f"Total dependencies: {report['total_dependencies']}")
    print(f"Average dependencies per module: {report['average_dependencies']:.1f}")
    print(f"Cycles found: {report['cycles_found']}")
    
    if report['cycles']:
        print(f"\n🔄 CYCLIC DEPENDENCIES:")
        for i, cycle in enumerate(report['cycles'], 1):
            print(f"  {i}. {' → '.join(cycle)}")
    else:
        print(f"\n✅ NO CYCLIC DEPENDENCIES FOUND")
    
    print(f"\n📈 HIGHEST COUPLING MODULES:")
    for module, dep_count in report['high_coupling_modules'][:5]:
        print(f"  {module}: {dep_count} dependencies")
    
    return report


if __name__ == "__main__":
    import sys
    root_dir = sys.argv[1] if len(sys.argv) > 1 else "src"
    analyze_dependencies(root_dir)


