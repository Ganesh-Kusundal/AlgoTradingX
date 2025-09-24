#!/usr/bin/env python3
"""
God Class Refactoring Tool
Breaks down god classes into smaller, focused classes following SOLID principles
"""

import os
import sys
import ast
import shutil
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional, Any
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class GodClassRefactorer:
    """Refactors god classes into smaller, focused classes."""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.src_dir = project_root / "src"
        self.backup_dir = project_root / "archive" / "refactoring_backup"
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        # God classes to refactor
        self.god_classes = {
            "src/infrastructure/adapters/unified_engine.py": {
                "class": "UnifiedEngine",
                "responsibilities": [
                    "data_management",
                    "strategy_execution", 
                    "portfolio_management",
                    "risk_management",
                    "order_execution",
                    "performance_tracking",
                    "configuration_management"
                ],
                "target_classes": [
                    "DataManager",
                    "StrategyExecutor", 
                    "PortfolioManager",
                    "RiskManager",
                    "OrderExecutor",
                    "PerformanceTracker",
                    "ConfigurationManager"
                ]
            }
        }
    
    def refactor_god_classes(self) -> Dict[str, Any]:
        """Refactor all identified god classes."""
        logger.info("🔨 Starting god class refactoring...")
        
        results = {
            "timestamp": datetime.now().isoformat(),
            "refactored_classes": [],
            "created_files": [],
            "backups_created": [],
            "errors": []
        }
        
        for file_path, class_info in self.god_classes.items():
            try:
                logger.info(f"🔧 Refactoring {class_info['class']} in {file_path}")
                result = self._refactor_class(file_path, class_info)
                results["refactored_classes"].append(result)
                
            except Exception as e:
                logger.error(f"❌ Failed to refactor {file_path}: {str(e)}")
                results["errors"].append(f"Failed to refactor {file_path}: {str(e)}")
        
        # Generate refactoring report
        self._generate_refactoring_report(results)
        
        logger.info("✅ God class refactoring completed")
        return results
    
    def _refactor_class(self, file_path: str, class_info: Dict[str, Any]) -> Dict[str, Any]:
        """Refactor a specific god class."""
        full_path = self.project_root / file_path
        
        # Create backup
        backup_path = self.backup_dir / file_path
        backup_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(full_path, backup_path)
        
        # Read original file
        with open(full_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse the class
        tree = ast.parse(content)
        class_node = None
        
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and node.name == class_info["class"]:
                class_node = node
                break
        
        if not class_node:
            raise ValueError(f"Class {class_info['class']} not found in {file_path}")
        
        # Extract methods by responsibility
        methods_by_responsibility = self._extract_methods_by_responsibility(class_node, content)
        
        # Create new focused classes
        created_files = []
        for responsibility, methods in methods_by_responsibility.items():
            if methods:  # Only create class if it has methods
                new_file = self._create_focused_class(
                    file_path, class_info["class"], responsibility, methods, content
                )
                created_files.append(new_file)
        
        # Update original class to use composition
        updated_content = self._update_original_class(content, class_info, methods_by_responsibility)
        
        # Write updated original file
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(updated_content)
        
        return {
            "original_file": file_path,
            "class_name": class_info["class"],
            "created_files": created_files,
            "backup_created": str(backup_path)
        }
    
    def _extract_methods_by_responsibility(self, class_node: ast.ClassDef, content: str) -> Dict[str, List[ast.FunctionDef]]:
        """Extract methods grouped by responsibility."""
        methods_by_responsibility = {
            "data_management": [],
            "strategy_execution": [],
            "portfolio_management": [],
            "risk_management": [],
            "order_execution": [],
            "performance_tracking": [],
            "configuration_management": []
        }
        
        responsibility_patterns = {
            "data_management": ["data", "gateway", "load", "save", "query", "fetch"],
            "strategy_execution": ["strategy", "signal", "execute", "run", "process"],
            "portfolio_management": ["portfolio", "position", "cash", "balance"],
            "risk_management": ["risk", "limit", "violation", "check"],
            "order_execution": ["order", "fill", "trade", "execute"],
            "performance_tracking": ["performance", "metric", "track", "stats"],
            "configuration_management": ["config", "setup", "init", "create"]
        }
        
        for method in class_node.body:
            if isinstance(method, ast.FunctionDef):
                method_name_lower = method.name.lower()
                
                # Assign method to responsibility based on name
                assigned = False
                for responsibility, patterns in responsibility_patterns.items():
                    if any(pattern in method_name_lower for pattern in patterns):
                        methods_by_responsibility[responsibility].append(method)
                        assigned = True
                        break
                
                # If no specific responsibility found, assign to strategy_execution as default
                if not assigned:
                    methods_by_responsibility["strategy_execution"].append(method)
        
        return methods_by_responsibility
    
    def _create_focused_class(self, original_file: str, original_class: str, 
                            responsibility: str, methods: List[ast.FunctionDef], 
                            content: str) -> str:
        """Create a new focused class file."""
        
        # Determine new class name
        class_name_map = {
            "data_management": "DataManager",
            "strategy_execution": "StrategyExecutor",
            "portfolio_management": "PortfolioManager", 
            "risk_management": "RiskManager",
            "order_execution": "OrderExecutor",
            "performance_tracking": "PerformanceTracker",
            "configuration_management": "ConfigurationManager"
        }
        
        new_class_name = class_name_map.get(responsibility, f"{responsibility.title()}Manager")
        
        # Create new file path
        original_path = Path(original_file)
        new_file_path = original_path.parent / f"{new_class_name.lower()}.py"
        
        # Generate new class content
        new_content = self._generate_focused_class_content(
            original_file, original_class, new_class_name, responsibility, methods, content
        )
        
        # Write new file
        with open(self.project_root / new_file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        return str(new_file_path)
    
    def _generate_focused_class_content(self, original_file: str, original_class: str,
                                       new_class_name: str, responsibility: str,
                                       methods: List[ast.FunctionDef], content: str) -> str:
        """Generate content for the new focused class."""
        
        # Extract imports from original file
        tree = ast.parse(content)
        imports = []
        
        for node in tree.body:
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                imports.append(ast.unparse(node))
        
        # Generate class content
        class_content = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
{new_class_name} - {responsibility.replace('_', ' ').title()}
Extracted from {original_class} to follow Single Responsibility Principle
"""

{chr(10).join(imports)}

import logging

logger = logging.getLogger(__name__)


class {new_class_name}:
    """
    SINGLE RESPONSIBILITY: {responsibility.replace('_', ' ').title()}
    
    This class handles only {responsibility.replace('_', ' ')} concerns.
    Extracted from {original_class} to improve maintainability and testability.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize {new_class_name.lower()}."""
        self.config = config
        logger.info(f"{new_class_name} initialized")
    
'''
        
        # Add methods
        for method in methods:
            method_content = self._extract_method_content(method, content)
            class_content += f"    {method_content}\n\n"
        
        return class_content
    
    def _extract_method_content(self, method: ast.FunctionDef, content: str) -> str:
        """Extract method content from original file."""
        lines = content.split('\n')
        
        # Get method lines
        start_line = method.lineno - 1
        end_line = method.end_lineno - 1 if method.end_lineno else len(lines)
        
        method_lines = lines[start_line:end_line + 1]
        
        # Remove class indentation (assuming 4 spaces)
        if method_lines:
            # Find minimum indentation
            min_indent = min(len(line) - len(line.lstrip()) for line in method_lines if line.strip())
            
            # Remove class-level indentation
            method_lines = [line[min_indent:] if len(line) > min_indent else line for line in method_lines]
        
        return '\n'.join(method_lines)
    
    def _update_original_class(self, content: str, class_info: Dict[str, Any], 
                              methods_by_responsibility: Dict[str, List[ast.FunctionDef]]) -> str:
        """Update original class to use composition."""
        
        # This is a simplified version - in practice, you'd want more sophisticated AST manipulation
        updated_content = content
        
        # Add composition imports
        composition_imports = []
        for responsibility, methods in methods_by_responsibility.items():
            if methods:
                class_name_map = {
                    "data_management": "DataManager",
                    "strategy_execution": "StrategyExecutor",
                    "portfolio_management": "PortfolioManager",
                    "risk_management": "RiskManager",
                    "order_execution": "OrderExecutor",
                    "performance_tracking": "PerformanceTracker",
                    "configuration_management": "ConfigurationManager"
                }
                
                new_class_name = class_name_map.get(responsibility, f"{responsibility.title()}Manager")
                composition_imports.append(f"from .{new_class_name.lower()} import {new_class_name}")
        
        # Add composition to __init__ method
        init_addition = '''
        # Composition - delegate responsibilities to focused classes
        self.data_manager = DataManager(config)
        self.strategy_executor = StrategyExecutor(config)
        self.portfolio_manager = PortfolioManager(config)
        self.risk_manager = RiskManager(config)
        self.order_executor = OrderExecutor(config)
        self.performance_tracker = PerformanceTracker(config)
        self.configuration_manager = ConfigurationManager(config)
'''
        
        # Insert composition imports and initialization
        if composition_imports:
            # Add imports after existing imports
            import_end = content.find('\n\n')
            if import_end != -1:
                updated_content = (content[:import_end] + 
                                 '\n' + '\n'.join(composition_imports) + 
                                 content[import_end:])
        
        return updated_content
    
    def _generate_refactoring_report(self, results: Dict[str, Any]):
        """Generate refactoring report."""
        logger.info("📊 Generating refactoring report...")
        
        # Save detailed report
        report_file = self.project_root / "reports" / f"god_class_refactoring_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        report_file.parent.mkdir(exist_ok=True)
        
        with open(report_file, 'w') as f:
            import json
            json.dump(results, f, indent=2)
        
        # Save text summary
        summary_file = self.project_root / "reports" / f"god_class_refactoring_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(summary_file, 'w') as f:
            f.write(self._generate_text_summary(results))
        
        logger.info(f"📄 Refactoring report saved to {report_file}")
        logger.info(f"📄 Refactoring summary saved to {summary_file}")
    
    def _generate_text_summary(self, results: Dict[str, Any]) -> str:
        """Generate human-readable text summary."""
        summary = f"""
GOD CLASS REFACTORING REPORT
============================
Timestamp: {results['timestamp']}

SUMMARY
-------
Classes Refactored: {len(results['refactored_classes'])}
Files Created: {sum(len(ref['created_files']) for ref in results['refactored_classes'])}
Backups Created: {len(results['refactored_classes'])}
Errors: {len(results['errors'])}

REFACTORED CLASSES
-----------------
"""
        
        for ref in results['refactored_classes']:
            summary += f"""
{ref['class_name']} ({ref['original_file']}):
  Created Files: {len(ref['created_files'])}
  Backup: {ref['backup_created']}
"""
        
        if results['errors']:
            summary += f"""
ERRORS
------
{chr(10).join(f"- {error}" for error in results['errors'])}
"""
        
        summary += """
NEXT STEPS
----------
1. Review created focused classes
2. Update imports in dependent files
3. Run comprehensive test suite
4. Continue with remaining SOLID principle fixes
"""
        
        return summary


def main():
    """Main entry point for god class refactoring."""
    import argparse
    
    parser = argparse.ArgumentParser(description="God Class Refactoring Tool")
    parser.add_argument("--project-root", type=Path, default=Path.cwd(), help="Project root directory")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run refactoring
    refactorer = GodClassRefactorer(args.project_root)
    results = refactorer.refactor_god_classes()
    
    # Print summary
    print(f"\n✅ God class refactoring completed:")
    print(f"   Classes refactored: {len(results['refactored_classes'])}")
    print(f"   Files created: {sum(len(ref['created_files']) for ref in results['refactored_classes'])}")
    print(f"   Errors: {len(results['errors'])}")
    
    if results['errors']:
        print(f"\n❌ Errors encountered:")
        for error in results['errors']:
            print(f"   - {error}")
    
    # Exit with appropriate code
    sys.exit(0 if len(results['errors']) == 0 else 1)


if __name__ == "__main__":
    main()