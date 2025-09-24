#!/usr/bin/env python3
"""
Baseline architecture analysis script.
Generates a report of current dependencies and violations.
"""
import ast
import os
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Set


def extract_imports(file_path: Path) -> Set[str]:
    """Extract all imports from a Python file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            tree = ast.parse(f.read())
    except (SyntaxError, UnicodeDecodeError):
        return set()
    
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.add(node.module)
    
    return imports


def analyze_dependencies() -> Dict[str, Dict[str, List[str]]]:
    """Analyze dependencies between architectural layers."""
    src_path = Path("src")
    dependencies = defaultdict(lambda: defaultdict(list))
    
    for py_file in src_path.rglob("*.py"):
        if py_file.name == "__init__.py":
            continue
            
        relative_path = py_file.relative_to(src_path)
        module_parts = list(relative_path.parts[:-1]) + [relative_path.stem]
        module_name = ".".join(module_parts)
        
        # Determine layer
        layer = relative_path.parts[0] if relative_path.parts else "unknown"
        
        imports = extract_imports(py_file)
        src_imports = [imp for imp in imports if imp.startswith("src.")]
        
        for imp in src_imports:
            imp_layer = imp.split(".")[1] if len(imp.split(".")) > 1 else "unknown"
            if imp_layer != layer:
                dependencies[layer][imp_layer].append(f"{module_name} -> {imp}")
    
    return dependencies


def generate_report():
    """Generate architecture analysis report."""
    print("🏗️  Clean Architecture Baseline Report")
    print("=" * 50)
    
    dependencies = analyze_dependencies()
    
    # Define layer hierarchy (inner to outer)
    layer_hierarchy = ["domain", "application", "adapters", "infrastructure", "apps", "core"]
    
    violations = []
    
    for source_layer, targets in dependencies.items():
        print(f"\n📦 {source_layer.upper()} layer dependencies:")
        
        for target_layer, deps in targets.items():
            print(f"  → {target_layer}: {len(deps)} dependencies")
            
            # Check for violations
            if source_layer == "domain" and target_layer in ["application", "adapters", "infrastructure", "apps", "core"]:
                violations.extend(deps)
            elif source_layer == "application" and target_layer in ["adapters", "infrastructure", "apps", "core"]:
                violations.extend(deps)
            elif source_layer in ["adapters", "infrastructure"] and target_layer in ["apps", "core"]:
                violations.extend(deps)
    
    print(f"\n🚨 Architecture Violations Found: {len(violations)}")
    if violations:
        print("\nTop 10 violations:")
        for violation in violations[:10]:
            print(f"  ❌ {violation}")
    
    # File size analysis
    print(f"\n📊 File Size Analysis:")
    large_files = []
    
    for py_file in Path("src").rglob("*.py"):
        if py_file.stat().st_size > 10000:  # > 10KB
            lines = len(py_file.read_text().splitlines())
            large_files.append((py_file, py_file.stat().st_size, lines))
    
    large_files.sort(key=lambda x: x[2], reverse=True)
    
    print(f"Files > 300 lines: {len([f for f in large_files if f[2] > 300])}")
    print(f"Files > 500 lines: {len([f for f in large_files if f[2] > 500])}")
    
    print("\nLargest files:")
    for file_path, size, lines in large_files[:10]:
        print(f"  📄 {file_path}: {lines} lines ({size/1024:.1f}KB)")


if __name__ == "__main__":
    generate_report()