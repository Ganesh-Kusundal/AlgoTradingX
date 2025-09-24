#!/usr/bin/env python3
"""
Interface Segregation Principle Fixer
Breaks down large interfaces into focused, role-specific interfaces
"""

import os
import sys
import ast
import shutil
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional, Any
import logging
from datetime import datetime
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class InterfaceSegregationFixer:
    """Fixes Interface Segregation Principle violations."""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.src_dir = project_root / "src"
        self.backup_dir = project_root / "archive" / "isp_backup"
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Large interfaces that need to be segregated
        self.large_interfaces = {
            "src/domain/services/trading/strategy_base.py": {
                "interface": "BaseStrategy",
                "methods": [
                    "on_bar", "on_tick", "on_signal", "on_order", "on_fill",
                    "calculate_signals", "get_strategy_stats", "validate_signal",
                    "initialize", "cleanup", "get_positions", "get_performance"
                ],
                "segregated_interfaces": [
                    "IStrategyExecution",
                    "IStrategyValidation", 
                    "IStrategyLifecycle",
                    "IStrategyReporting"
                ]
            }
        }
    
    def fix_interface_segregation(self) -> Dict[str, Any]:
        """Fix Interface Segregation Principle violations."""
        logger.info("🔌 Starting Interface Segregation Principle fixes...")
        
        results = {
            "timestamp": datetime.now().isoformat(),
            "interfaces_segregated": [],
            "new_interfaces_created": [],
            "files_modified": [],
            "errors": []
        }
        
        try:
            for file_path, interface_info in self.large_interfaces.items():
                logger.info(f"🔧 Segregating interface {interface_info['interface']} in {file_path}")
                result = self._segregate_interface(file_path, interface_info, results)
                results["interfaces_segregated"].append(interface_info["interface"])
            
            # Generate ISP report
            self._generate_isp_report(results)
            
            logger.info("✅ Interface Segregation Principle fixes completed")
            
        except Exception as e:
            logger.error(f"❌ Interface segregation failed: {str(e)}")
            results["errors"].append(str(e))
        
        return results
    
    def _segregate_interface(self, file_path: str, interface_info: Dict[str, Any], results: Dict[str, Any]):
        """Segregate a large interface into smaller, focused interfaces."""
        full_path = self.project_root / file_path
        
        if not full_path.exists():
            logger.warning(f"File {file_path} does not exist, skipping")
            return
        
        # Create backup
        backup_path = self.backup_dir / file_path
        backup_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(full_path, backup_path)
        
        # Read file content
        with open(full_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Create segregated interfaces
        segregated_interfaces = self._create_segregated_interfaces(interface_info)
        
        # Write segregated interfaces to new files
        for interface_name, interface_content in segregated_interfaces.items():
            interface_file = f"src/domain/interfaces/{interface_name.lower()}.py"
            interface_path = self.project_root / interface_file
            interface_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(interface_path, 'w') as f:
                f.write(interface_content)
            
            results["new_interfaces_created"].append(interface_file)
            logger.info(f"✅ Created segregated interface: {interface_file}")
        
        # Modify original file to use segregated interfaces
        modified_content = self._modify_original_interface(content, interface_info, segregated_interfaces)
        
        # Write modified content
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(modified_content)
        
        results["files_modified"].append(file_path)
        logger.info(f"✅ Modified original interface: {file_path}")
    
    def _create_segregated_interfaces(self, interface_info: Dict[str, Any]) -> Dict[str, str]:
        """Create segregated interfaces from large interface."""
        interface_name = interface_info["interface"]
        methods = interface_info["methods"]
        segregated_names = interface_info["segregated_interfaces"]
        
        # Group methods by responsibility
        method_groups = {
            "IStrategyExecution": ["on_bar", "on_tick", "on_signal", "on_order", "on_fill"],
            "IStrategyValidation": ["validate_signal"],
            "IStrategyLifecycle": ["initialize", "cleanup"],
            "IStrategyReporting": ["get_strategy_stats", "get_positions", "get_performance"]
        }
        
        segregated_interfaces = {}
        
        for interface_name_new, method_list in method_groups.items():
            interface_content = f'''#!/usr/bin/env python3
"""
{interface_name_new} - Segregated Interface
Extracted from {interface_name} to follow Interface Segregation Principle
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from src.domain.value_objects.market_data.symbol import Symbol as TradingSymbol
from src.domain.services.trading.strategy_base import Signal, Bar, Tick, Order, Fill

class {interface_name_new}(ABC):
    """
    SINGLE RESPONSIBILITY: {interface_name_new.replace('I', '').replace('Strategy', ' Strategy ')}
    
    This interface contains only methods related to {interface_name_new.replace('I', '').replace('Strategy', ' strategy ')}.
    Extracted from {interface_name} to improve interface segregation.
    """
'''
            
            # Add methods to interface
            for method in method_list:
                if method in methods:
                    method_signature = self._get_method_signature(method)
                    interface_content += f'''
    @abstractmethod
    def {method_signature}:
        """{method.replace('_', ' ').title()} method."""
        pass
'''
            
            segregated_interfaces[interface_name_new] = interface_content
        
        return segregated_interfaces
    
    def _get_method_signature(self, method_name: str) -> str:
        """Get method signature based on method name."""
        signatures = {
            "on_bar": "on_bar(self, bar: Bar) -> None",
            "on_tick": "on_tick(self, tick: Tick) -> None", 
            "on_signal": "on_signal(self, signal: Signal) -> None",
            "on_order": "on_order(self, order: Order) -> None",
            "on_fill": "on_fill(self, fill: Fill) -> None",
            "validate_signal": "validate_signal(self, signal: Signal) -> bool",
            "initialize": "initialize(self) -> None",
            "cleanup": "cleanup(self) -> None",
            "get_strategy_stats": "get_strategy_stats(self) -> Dict[str, Any]",
            "get_positions": "get_positions(self) -> Dict[str, Any]",
            "get_performance": "get_performance(self) -> Dict[str, Any]",
            "calculate_signals": "calculate_signals(self) -> List[Signal]"
        }
        
        return signatures.get(method_name, f"{method_name}(self) -> Any")
    
    def _modify_original_interface(self, content: str, interface_info: Dict[str, Any], 
                                  segregated_interfaces: Dict[str, str]) -> str:
        """Modify original interface to inherit from segregated interfaces."""
        interface_name = interface_info["interface"]
        segregated_names = interface_info["segregated_interfaces"]
        
        # Add imports for segregated interfaces
        imports = []
        for segregated_name in segregated_names:
            imports.append(f"from src.domain.interfaces.{segregated_name.lower()} import {segregated_name}")
        
        # Find where to insert imports
        lines = content.split('\n')
        import_end = 0
        for i, line in enumerate(lines):
            if line.strip().startswith('import ') or line.strip().startswith('from '):
                import_end = i + 1
            elif line.strip() and not line.strip().startswith('#'):
                break
        
        # Insert segregated interface imports
        for import_line in imports:
            if import_line not in content:
                lines.insert(import_end, import_line)
                import_end += 1
        
        # Modify class definition to inherit from segregated interfaces
        modified_content = '\n'.join(lines)
        
        # Find class definition and modify inheritance
        class_pattern = f"class {interface_name}"
        if class_pattern in modified_content:
            # Replace class definition to inherit from segregated interfaces
            inheritance = ", ".join(segregated_names)
            old_class_def = f"class {interface_name}(ABC):"
            new_class_def = f"class {interface_name}({inheritance}):"
            modified_content = modified_content.replace(old_class_def, new_class_def)
        
        return modified_content
    
    def _generate_isp_report(self, results: Dict[str, Any]):
        """Generate Interface Segregation Principle report."""
        logger.info("📊 Generating ISP report...")
        
        # Save detailed report
        report_file = self.project_root / "reports" / f"interface_segregation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        report_file.parent.mkdir(exist_ok=True)
        
        with open(report_file, 'w') as f:
            import json
            json.dump(results, f, indent=2)
        
        # Save text summary
        summary_file = self.project_root / "reports" / f"interface_segregation_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(summary_file, 'w') as f:
            f.write(self._generate_text_summary(results))
        
        logger.info(f"📄 ISP report saved to {report_file}")
        logger.info(f"📄 Summary saved to {summary_file}")
    
    def _generate_text_summary(self, results: Dict[str, Any]) -> str:
        """Generate human-readable text summary."""
        summary = f"""
INTERFACE SEGREGATION PRINCIPLE FIX REPORT
==========================================
Timestamp: {results['timestamp']}

SUMMARY
-------
Interfaces Segregated: {len(results['interfaces_segregated'])}
New Interfaces Created: {len(results['new_interfaces_created'])}
Files Modified: {len(results['files_modified'])}

INTERFACES SEGREGATED
--------------------
{chr(10).join(f"- {interface}" for interface in results['interfaces_segregated'])}

NEW INTERFACES CREATED
---------------------
{chr(10).join(f"- {interface}" for interface in results['new_interfaces_created'])}

FILES MODIFIED
--------------
{chr(10).join(f"- {file}" for file in results['files_modified'])}

INTERFACE SEGREGATION BENEFITS
-----------------------------
✅ Clients don't depend on unused methods
✅ Smaller, focused interfaces
✅ Better separation of concerns
✅ Easier to implement and test
✅ Reduced coupling between components

NEXT STEPS
----------
1. Update implementations to use segregated interfaces
2. Update tests to use focused interfaces
3. Verify all components work with new interfaces
4. Continue with remaining SOLID principle fixes
"""
        
        return summary


def main():
    """Main entry point for interface segregation fixer."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Interface Segregation Principle Fixer")
    parser.add_argument("--project-root", type=Path, default=Path.cwd(), help="Project root directory")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run interface segregation fixes
    isp_fixer = InterfaceSegregationFixer(args.project_root)
    results = isp_fixer.fix_interface_segregation()
    
    # Print summary
    print(f"\n✅ Interface Segregation Principle fixes completed:")
    print(f"   Interfaces segregated: {len(results['interfaces_segregated'])}")
    print(f"   New interfaces created: {len(results['new_interfaces_created'])}")
    print(f"   Files modified: {len(results['files_modified'])}")
    
    if results['errors']:
        print(f"\n❌ Errors encountered:")
        for error in results['errors']:
            print(f"   - {error}")
    
    # Exit with appropriate code
    sys.exit(0 if len(results['errors']) == 0 else 1)


if __name__ == "__main__":
    main()