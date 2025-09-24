#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Strategy Migration Script

Migrates existing strategies to the unified BaseStrategy interface.
This script analyzes existing strategies and helps with the conversion process.
"""

import os
import sys
import ast
import importlib.util
from pathlib import Path
from typing import List, Dict, Any, Tuple
import argparse

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


class StrategyAnalyzer:
    """Analyzes existing strategy implementations."""
    
    def __init__(self):
        self.strategies_found: List[Dict[str, Any]] = []
        self.issues_found: List[Dict[str, Any]] = []
    
    def analyze_strategy_file(self, file_path: Path) -> Dict[str, Any]:
        """Analyze a single strategy file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Parse AST
            tree = ast.parse(content)
            
            strategy_info = {
                'file_path': str(file_path),
                'classes': [],
                'methods': [],
                'imports': [],
                'interface_used': None,
                'migration_needed': False
            }
            
            # Analyze AST
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    class_info = self._analyze_class(node)
                    strategy_info['classes'].append(class_info)
                    
                    # Check if it's a strategy class
                    if self._is_strategy_class(class_info):
                        strategy_info['interface_used'] = self._detect_interface(class_info)
                        strategy_info['migration_needed'] = strategy_info['interface_used'] != 'BaseStrategy'
                
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        strategy_info['imports'].append(alias.name)
                        
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        for alias in node.names:
                            strategy_info['imports'].append(f"{node.module}.{alias.name}")
            
            return strategy_info
            
        except Exception as e:
            self.issues_found.append({
                'file_path': str(file_path),
                'error': str(e),
                'type': 'analysis_error'
            })
            return None
    
    def _analyze_class(self, class_node: ast.ClassDef) -> Dict[str, Any]:
        """Analyze a class definition."""
        class_info = {
            'name': class_node.name,
            'bases': [self._get_base_name(base) for base in class_node.bases],
            'methods': [],
            'has_init': False,
            'has_calculate_signals': False,
            'has_on_bar': False,
            'has_on_tick': False
        }
        
        for node in class_node.body:
            if isinstance(node, ast.FunctionDef):
                method_info = {
                    'name': node.name,
                    'args': [arg.arg for arg in node.args.args if arg.arg != 'self'],
                    'has_decorator': bool(node.decorator_list)
                }
                class_info['methods'].append(method_info)
                
                # Track key methods
                if node.name == '__init__':
                    class_info['has_init'] = True
                elif node.name == 'calculate_signals':
                    class_info['has_calculate_signals'] = True
                elif node.name == 'on_bar':
                    class_info['has_on_bar'] = True
                elif node.name == 'on_tick':
                    class_info['has_on_tick'] = True
        
        return class_info
    
    def _get_base_name(self, base_node) -> str:
        """Get base class name from AST node."""
        if isinstance(base_node, ast.Name):
            return base_node.id
        elif isinstance(base_node, ast.Attribute):
            return f"{base_node.value.id}.{base_node.attr}" if hasattr(base_node.value, 'id') else base_node.attr
        else:
            return str(base_node)
    
    def _is_strategy_class(self, class_info: Dict[str, Any]) -> bool:
        """Check if class is a strategy class."""
        # Check for strategy-like base classes
        strategy_bases = ['Strategy', 'BaseStrategy', 'StrategyInterface', 'StrategyProtocol']
        for base in class_info['bases']:
            if any(strategy_base in base for strategy_base in strategy_bases):
                return True
        
        # Check for strategy-like methods
        if class_info['has_calculate_signals'] or class_info['has_on_bar']:
            return True
        
        # Check class name
        if 'strategy' in class_info['name'].lower():
            return True
        
        return False
    
    def _detect_interface(self, class_info: Dict[str, Any]) -> str:
        """Detect which interface the strategy is using."""
        for base in class_info['bases']:
            if 'BaseStrategy' in base:
                return 'BaseStrategy'
            elif base == 'Strategy':
                return 'Strategy'  # Legacy
            elif 'StrategyInterface' in base:
                return 'StrategyInterface'
            elif 'StrategyProtocol' in base:
                return 'StrategyProtocol'
        
        # Infer from methods
        if class_info['has_on_bar']:
            return 'BaseStrategy'  # Modern interface
        elif class_info['has_calculate_signals']:
            return 'Strategy'  # Legacy interface
        
        return 'Unknown'
    
    def scan_strategies_directory(self, strategies_dir: Path) -> None:
        """Scan strategies directory for all strategy files."""
        if not strategies_dir.exists():
            print(f"Strategies directory not found: {strategies_dir}")
            return
        
        strategy_files = list(strategies_dir.glob("*.py"))
        strategy_files.extend(strategies_dir.glob("**/*.py"))
        
        print(f"Found {len(strategy_files)} Python files to analyze...")
        
        for file_path in strategy_files:
            if file_path.name == '__init__.py':
                continue
                
            print(f"Analyzing: {file_path.relative_to(project_root)}")
            strategy_info = self.analyze_strategy_file(file_path)
            
            if strategy_info:
                # Only include files that actually contain strategies
                has_strategies = any(
                    self._is_strategy_class(class_info) 
                    for class_info in strategy_info['classes']
                )
                
                if has_strategies:
                    self.strategies_found.append(strategy_info)
    
    def generate_migration_report(self) -> str:
        """Generate migration report."""
        report = []
        report.append("=" * 80)
        report.append("STRATEGY MIGRATION ANALYSIS REPORT")
        report.append("=" * 80)
        report.append("")
        
        # Summary
        total_files = len(self.strategies_found)
        migration_needed = sum(1 for s in self.strategies_found if s['migration_needed'])
        
        report.append(f"📊 SUMMARY:")
        report.append(f"   • Total strategy files: {total_files}")
        report.append(f"   • Files needing migration: {migration_needed}")
        report.append(f"   • Files already using BaseStrategy: {total_files - migration_needed}")
        report.append(f"   • Analysis issues: {len(self.issues_found)}")
        report.append("")
        
        # Interface usage breakdown
        interface_counts = {}
        for strategy in self.strategies_found:
            interface = strategy['interface_used']
            interface_counts[interface] = interface_counts.get(interface, 0) + 1
        
        report.append(f"🔍 INTERFACE USAGE:")
        for interface, count in interface_counts.items():
            report.append(f"   • {interface}: {count} files")
        report.append("")
        
        # Files needing migration
        if migration_needed > 0:
            report.append(f"🚨 FILES REQUIRING MIGRATION:")
            for strategy in self.strategies_found:
                if strategy['migration_needed']:
                    file_path = Path(strategy['file_path']).relative_to(project_root)
                    interface = strategy['interface_used']
                    strategy_classes = [c['name'] for c in strategy['classes'] if self._is_strategy_class(c)]
                    
                    report.append(f"   📁 {file_path}")
                    report.append(f"      Current interface: {interface}")
                    report.append(f"      Strategy classes: {', '.join(strategy_classes)}")
                    
                    # Migration complexity assessment
                    complexity = self._assess_migration_complexity(strategy)
                    report.append(f"      Migration complexity: {complexity}")
                    report.append("")
        
        # Files already migrated
        already_migrated = [s for s in self.strategies_found if not s['migration_needed']]
        if already_migrated:
            report.append(f"✅ FILES ALREADY USING UNIFIED INTERFACE:")
            for strategy in already_migrated:
                file_path = Path(strategy['file_path']).relative_to(project_root)
                strategy_classes = [c['name'] for c in strategy['classes'] if self._is_strategy_class(c)]
                report.append(f"   📁 {file_path}")
                report.append(f"      Strategy classes: {', '.join(strategy_classes)}")
            report.append("")
        
        # Issues found
        if self.issues_found:
            report.append(f"⚠️  ANALYSIS ISSUES:")
            for issue in self.issues_found:
                file_path = Path(issue['file_path']).relative_to(project_root)
                report.append(f"   📁 {file_path}")
                report.append(f"      Error: {issue['error']}")
            report.append("")
        
        # Migration recommendations
        report.append(f"📋 MIGRATION RECOMMENDATIONS:")
        report.append(f"   1. Start with SIMPLE strategies (low complexity)")
        report.append(f"   2. Test each migration thoroughly with real data")
        report.append(f"   3. Maintain backward compatibility during transition")
        report.append(f"   4. Update tests to use unified interface")
        report.append(f"   5. Remove deprecated interface files once migration complete")
        report.append("")
        
        return "\n".join(report)
    
    def _assess_migration_complexity(self, strategy_info: Dict[str, Any]) -> str:
        """Assess migration complexity for a strategy."""
        complexity_score = 0
        
        for class_info in strategy_info['classes']:
            if not self._is_strategy_class(class_info):
                continue
            
            # Complex if many methods
            if len(class_info['methods']) > 8:
                complexity_score += 2
            elif len(class_info['methods']) > 5:
                complexity_score += 1
            
            # Complex if using old interface
            if strategy_info['interface_used'] == 'Strategy':
                complexity_score += 2
            
            # Complex if no on_bar method (needs major restructuring)
            if not class_info['has_on_bar']:
                complexity_score += 3
        
        if complexity_score <= 2:
            return "LOW (straightforward migration)"
        elif complexity_score <= 4:
            return "MEDIUM (some refactoring needed)"
        else:
            return "HIGH (significant restructuring required)"


def create_migration_template(strategy_name: str, output_path: Path) -> None:
    """Create a migration template for a strategy."""
    template = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
{strategy_name} - Unified Interface Implementation.

MIGRATED from legacy interface to unified BaseStrategy.
"""

from typing import Dict, List, Any
from src.core.strategy_base import BaseStrategy, Signal, Bar, Tick, StrategyContext, SignalType
from src.domain.value_objects import TradingSymbol, Price


class {strategy_name}(BaseStrategy):
    """
    {strategy_name} - Production Ready.
    
    TODO: Add strategy description here
    """

    def __init__(self, strategy_id: str, config: Dict[str, Any]):
        """Initialize strategy."""
        super().__init__(strategy_id, config)
        
        # TODO: Extract parameters from config
        # self.param1 = self.parameters.get('param1', default_value)
        # self.param2 = self.parameters.get('param2', default_value)
        
        # TODO: Initialize internal state
        # self._state = {{}}

    def on_start(self, ctx: StrategyContext) -> None:
        """Initialize strategy when trading starts."""
        self._context = ctx
        
        # TODO: Initialize strategy state
        print(f"[{{self.strategy_id}}] {strategy_name} started in {{ctx.mode}} mode")

    def on_bar(self, bar: Bar, ctx: StrategyContext) -> List[Signal]:
        """Process bar and generate signals."""
        signals = []
        
        # TODO: Implement main strategy logic here
        # This replaces the old calculate_signals() method
        
        # Example signal creation:
        # signal = Signal(
        #     symbol=bar.symbol,
        #     signal_type=SignalType.BUY,  # or SELL, HOLD, EXIT
        #     strength=0.8,  # confidence 0.0 to 1.0
        #     price=bar.close,
        #     timestamp=bar.timestamp,
        #     strategy_id=self.strategy_id,
        #     metadata={{'reason': 'explanation'}}
        # )
        # signals.append(signal)
        
        return signals

    def on_tick(self, tick: Tick, ctx: StrategyContext) -> List[Signal]:
        """Handle tick data (live trading mode)."""
        # TODO: Implement tick-level logic if needed
        return []

    def on_stop(self, ctx: StrategyContext) -> None:
        """Cleanup when strategy stops."""
        print(f"[{{self.strategy_id}}] {strategy_name} stopped")
        
        # TODO: Save state, log final metrics, etc.

    def get_parameters(self) -> Dict[str, Any]:
        """Get current strategy parameters."""
        return {{
            # TODO: Return all strategy parameters
            # 'param1': self.param1,
            # 'param2': self.param2,
            'strategy_type': '{strategy_name.lower()}',
        }}


# Register the strategy
from src.core.strategy_base import StrategyFactory
StrategyFactory.register('{strategy_name.lower()}', {strategy_name})
'''

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(template)
    
    print(f"Created migration template: {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Analyze and migrate trading strategies")
    parser.add_argument('--analyze', action='store_true', help="Analyze existing strategies")
    parser.add_argument('--report', action='store_true', help="Generate migration report")
    parser.add_argument('--template', help="Create migration template for strategy name")
    parser.add_argument('--output', help="Output directory for templates")
    
    args = parser.parse_args()
    
    if not any([args.analyze, args.report, args.template]):
        parser.print_help()
        return
    
    analyzer = StrategyAnalyzer()
    
    if args.analyze or args.report:
        # Scan strategies
        strategies_dir = project_root / 'src' / 'strategies'
        core_strategies = project_root / 'src' / 'core'
        
        print("Scanning strategies directory...")
        analyzer.scan_strategies_directory(strategies_dir)
        
        print("Scanning core directory for strategies...")
        analyzer.scan_strategies_directory(core_strategies)
        
        if args.report:
            report = analyzer.generate_migration_report()
            print(report)
            
            # Save report to file
            report_path = project_root / 'reports' / 'strategy_migration_report.txt'
            report_path.parent.mkdir(exist_ok=True)
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"Report saved to: {report_path}")
    
    if args.template:
        output_dir = Path(args.output) if args.output else project_root / 'src' / 'strategies'
        output_path = output_dir / f"{args.template.lower()}_unified.py"
        create_migration_template(args.template, output_path)


if __name__ == "__main__":
    main()