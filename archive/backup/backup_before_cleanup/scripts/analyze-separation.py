#!/usr/bin/env python3
"""
Separation of Concerns Analysis Script

Analyzes the current codebase and creates a migration plan for proper
Clean Architecture layer separation.
"""

import os
from pathlib import Path
from typing import Dict, List, Set
import ast


def analyze_file_purpose(file_path: Path) -> str:
    """Analyze a file to determine its architectural purpose."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except (UnicodeDecodeError, PermissionError):
        return "unknown"
    
    # Analyze based on patterns
    if "class.*Port" in content or "ABC" in content and "abstractmethod" in content:
        return "port"
    elif "class.*Adapter" in content or "implements" in content:
        return "adapter"
    elif "class.*Entity" in content or "dataclass" in content:
        return "entity"
    elif "class.*Service" in content and "domain" in str(file_path):
        return "domain_service"
    elif "class.*Service" in content:
        return "application_service"
    elif "class.*UseCase" in content:
        return "use_case"
    elif "Exception" in content or "Error" in content:
        return "exception"
    elif "def main" in content or "if __name__" in content:
        return "entry_point"
    elif "config" in str(file_path).lower() or "settings" in str(file_path).lower():
        return "configuration"
    elif "test" in str(file_path).lower():
        return "test"
    else:
        return "utility"


def create_separation_plan():
    """Create a comprehensive separation plan."""
    src_path = Path("src")
    
    # Current structure analysis
    current_files = {}
    for py_file in src_path.rglob("*.py"):
        if py_file.name == "__init__.py":
            continue
        
        relative_path = py_file.relative_to(src_path)
        current_layer = relative_path.parts[0] if relative_path.parts else "root"
        purpose = analyze_file_purpose(py_file)
        
        current_files[str(relative_path)] = {
            'current_layer': current_layer,
            'purpose': purpose,
            'size_kb': py_file.stat().st_size / 1024,
            'lines': len(py_file.read_text().splitlines()) if py_file.stat().st_size < 100000 else 0
        }
    
    # Define target architecture
    target_mapping = {
        'port': 'application/ports',
        'adapter': 'adapters',
        'entity': 'domain/entities',
        'domain_service': 'domain/services',
        'application_service': 'application/services',
        'use_case': 'application/use_cases',
        'exception': 'domain/exceptions',
        'entry_point': 'apps',
        'configuration': 'config',
        'utility': 'shared'
    }
    
    # Create migration plan
    migration_plan = {}
    violations = []
    
    for file_path, info in current_files.items():
        current_layer = info['current_layer']
        purpose = info['purpose']
        target_layer = target_mapping.get(purpose, 'shared')
        
        if not file_path.startswith(target_layer):
            migration_plan[file_path] = {
                'from': current_layer,
                'to': target_layer,
                'purpose': purpose,
                'size_kb': info['size_kb'],
                'lines': info['lines'],
                'priority': _calculate_priority(info)
            }
    
    return migration_plan, current_files


def _calculate_priority(info: Dict) -> int:
    """Calculate migration priority (1=highest, 5=lowest)."""
    # Ports and adapters are highest priority
    if info['purpose'] in ['port', 'adapter']:
        return 1
    # Large files that violate SRP
    elif info['lines'] > 500:
        return 2
    # Services and use cases
    elif info['purpose'] in ['domain_service', 'application_service', 'use_case']:
        return 2
    # Entities and exceptions
    elif info['purpose'] in ['entity', 'exception']:
        return 3
    # Configuration and utilities
    else:
        return 4


def print_separation_plan():
    """Print the separation plan."""
    migration_plan, current_files = create_separation_plan()
    
    print("🏗️  Clean Architecture Separation Plan")
    print("=" * 60)
    
    # Group by priority
    by_priority = {}
    for file_path, info in migration_plan.items():
        priority = info['priority']
        if priority not in by_priority:
            by_priority[priority] = []
        by_priority[priority].append((file_path, info))
    
    priority_names = {
        1: "🔥 CRITICAL (Ports & Adapters)",
        2: "⚡ HIGH (Services & Large Files)", 
        3: "📋 MEDIUM (Entities & Exceptions)",
        4: "🔧 LOW (Config & Utilities)"
    }
    
    for priority in sorted(by_priority.keys()):
        print(f"\n{priority_names[priority]}")
        print("-" * 40)
        
        files = sorted(by_priority[priority], key=lambda x: x[1]['lines'], reverse=True)
        for file_path, info in files:
            size_info = f"{info['size_kb']:.1f}KB"
            if info['lines'] > 0:
                size_info += f", {info['lines']} lines"
            
            print(f"  📄 {file_path}")
            print(f"     {info['from']} → {info['to']} ({info['purpose']}) [{size_info}]")
    
    # Summary statistics
    print(f"\n📊 Migration Summary")
    print("-" * 40)
    print(f"Total files to migrate: {len(migration_plan)}")
    print(f"Files already in correct location: {len(current_files) - len(migration_plan)}")
    
    # Layer distribution
    target_layers = {}
    for info in migration_plan.values():
        layer = info['to'].split('/')[0]
        target_layers[layer] = target_layers.get(layer, 0) + 1
    
    print(f"\nTarget layer distribution:")
    for layer, count in sorted(target_layers.items()):
        print(f"  {layer}: {count} files")


if __name__ == "__main__":
    print_separation_plan()