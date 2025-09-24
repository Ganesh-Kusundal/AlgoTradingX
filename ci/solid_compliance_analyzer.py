#!/usr/bin/env python3
"""
SOLID Principles Compliance Analyzer and Refactoring Tool
Analyzes and fixes SOLID principle violations in the codebase
"""

import os
import sys
import ast
import json
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional, Any
import logging
from datetime import datetime
import re

logger = logging.getLogger(__name__)


class SOLIDComplianceAnalyzer:
    """Analyzes SOLID principles compliance and provides refactoring recommendations."""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.src_dir = project_root / "src"
        self.violations = {
            "single_responsibility": [],
            "open_closed": [],
            "liskov_substitution": [],
            "interface_segregation": [],
            "dependency_inversion": []
        }
        self.refactoring_plan = []
    
    def analyze_solid_compliance(self) -> Dict[str, Any]:
        """Analyze SOLID principles compliance across the codebase."""
        logger.info("🔍 Analyzing SOLID principles compliance...")
        
        # Analyze each SOLID principle
        self._analyze_single_responsibility()
        self._analyze_open_closed()
        self._analyze_liskov_substitution()
        self._analyze_interface_segregation()
        self._analyze_dependency_inversion()
        
        # Generate refactoring plan
        self._generate_refactoring_plan()
        
        # Generate report
        report = self._generate_compliance_report()
        
        logger.info("✅ SOLID compliance analysis completed")
        return report
    
    def _analyze_single_responsibility(self):
        """Analyze Single Responsibility Principle violations."""
        logger.info("📋 Analyzing Single Responsibility Principle...")
        
        # Find god classes (classes with too many responsibilities)
        god_classes = self._find_god_classes()
        for class_info in god_classes:
            self.violations["single_responsibility"].append({
                "type": "god_class",
                "file": class_info["file"],
                "class": class_info["class"],
                "line_count": class_info["line_count"],
                "methods": class_info["methods"],
                "responsibilities": class_info["responsibilities"],
                "severity": "high" if class_info["line_count"] > 300 else "medium"
            })
        
        # Find classes with mixed concerns
        mixed_concerns = self._find_mixed_concerns()
        for concern in mixed_concerns:
            self.violations["single_responsibility"].append({
                "type": "mixed_concerns",
                "file": concern["file"],
                "class": concern["class"],
                "concerns": concern["concerns"],
                "severity": "medium"
            })
    
    def _analyze_open_closed(self):
        """Analyze Open/Closed Principle violations."""
        logger.info("🔓 Analyzing Open/Closed Principle...")
        
        # Find hard-coded types and switch statements
        hard_coded_types = self._find_hard_coded_types()
        for violation in hard_coded_types:
            self.violations["open_closed"].append({
                "type": "hard_coded_types",
                "file": violation["file"],
                "class": violation.get("class", "unknown"),
                "method": violation.get("method", "unknown"),
                "line": violation["line"],
                "code": violation["code"],
                "severity": "medium"
            })
        
        # Find non-extensible factory patterns
        factory_violations = self._find_factory_violations()
        for violation in factory_violations:
            self.violations["open_closed"].append({
                "type": "non_extensible_factory",
                "file": violation["file"],
                "class": violation["class"],
                "severity": "high"
            })
    
    def _analyze_liskov_substitution(self):
        """Analyze Liskov Substitution Principle violations."""
        logger.info("🔄 Analyzing Liskov Substitution Principle...")
        
        # Find interface violations
        interface_violations = self._find_interface_violations()
        for violation in interface_violations:
            self.violations["liskov_substitution"].append({
                "type": "interface_violation",
                "file": violation["file"],
                "class": violation["class"],
                "interface": violation["interface"],
                "violation": violation["violation"],
                "severity": "high"
            })
    
    def _analyze_interface_segregation(self):
        """Analyze Interface Segregation Principle violations."""
        logger.info("🔌 Analyzing Interface Segregation Principle...")
        
        # Find large interfaces
        large_interfaces = self._find_large_interfaces()
        for interface in large_interfaces:
            self.violations["interface_segregation"].append({
                "type": "large_interface",
                "file": interface["file"],
                "interface": interface["interface"],
                "methods": interface["methods"],
                "severity": "medium"
            })
        
        # Find interfaces with unused methods
        unused_methods = self._find_unused_interface_methods()
        for violation in unused_methods:
            self.violations["interface_segregation"].append({
                "type": "unused_methods",
                "file": violation["file"],
                "interface": violation["interface"],
                "unused_methods": violation["unused_methods"],
                "severity": "low"
            })
    
    def _analyze_dependency_inversion(self):
        """Analyze Dependency Inversion Principle violations."""
        logger.info("⬆️ Analyzing Dependency Inversion Principle...")
        
        # Find direct dependencies on concrete classes
        concrete_dependencies = self._find_concrete_dependencies()
        for dep in concrete_dependencies:
            self.violations["dependency_inversion"].append({
                "type": "concrete_dependency",
                "file": dep["file"],
                "class": dep["class"],
                "concrete_class": dep["concrete_class"],
                "severity": "high"
            })
        
        # Find hard-coded dependencies
        hard_coded_deps = self._find_hard_coded_dependencies()
        for dep in hard_coded_deps:
            self.violations["dependency_inversion"].append({
                "type": "hard_coded_dependency",
                "file": dep["file"],
                "class": dep["class"],
                "dependency": dep["dependency"],
                "severity": "medium"
            })
    
    def _find_god_classes(self) -> List[Dict[str, Any]]:
        """Find god classes (classes with too many responsibilities)."""
        god_classes = []
        
        for py_file in self.src_dir.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                tree = ast.parse(content)
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef):
                        # Count lines and methods
                        line_count = self._count_class_lines(content, node)
                        methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
                        
                        # Identify responsibilities based on method names
                        responsibilities = self._identify_responsibilities(methods)
                        
                        # Check if it's a god class
                        if line_count > 200 or len(methods) > 15 or len(responsibilities) > 3:
                            god_classes.append({
                                "file": str(py_file.relative_to(self.project_root)),
                                "class": node.name,
                                "line_count": line_count,
                                "methods": methods,
                                "responsibilities": responsibilities
                            })
            
            except Exception as e:
                logger.warning(f"Could not analyze {py_file}: {e}")
        
        return god_classes
    
    def _find_mixed_concerns(self) -> List[Dict[str, Any]]:
        """Find classes with mixed concerns."""
        mixed_concerns = []
        
        concern_patterns = {
            "data_access": ["save", "load", "query", "insert", "update", "delete"],
            "business_logic": ["calculate", "process", "validate", "transform"],
            "presentation": ["render", "display", "format", "print"],
            "infrastructure": ["connect", "disconnect", "initialize", "cleanup"],
            "validation": ["validate", "check", "verify", "assert"]
        }
        
        for py_file in self.src_dir.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                tree = ast.parse(content)
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef):
                        methods = [n.name.lower() for n in node.body if isinstance(n, ast.FunctionDef)]
                        
                        # Check for mixed concerns
                        concerns = []
                        for concern_type, patterns in concern_patterns.items():
                            if any(pattern in method for method in methods for pattern in patterns):
                                concerns.append(concern_type)
                        
                        if len(concerns) > 2:  # More than 2 concerns = mixed
                            mixed_concerns.append({
                                "file": str(py_file.relative_to(self.project_root)),
                                "class": node.name,
                                "concerns": concerns
                            })
            
            except Exception as e:
                logger.warning(f"Could not analyze {py_file}: {e}")
        
        return mixed_concerns
    
    def _find_hard_coded_types(self) -> List[Dict[str, Any]]:
        """Find hard-coded types and switch statements."""
        violations = []
        
        for py_file in self.src_dir.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                
                for i, line in enumerate(lines):
                    # Look for hard-coded type checks
                    if re.search(r'if.*type\(.*\)\s*==', line) or re.search(r'isinstance\(.*,.*str\)', line):
                        violations.append({
                            "file": str(py_file.relative_to(self.project_root)),
                            "line": i + 1,
                            "code": line.strip(),
                            "type": "hard_coded_type_check"
                        })
                    
                    # Look for switch-like if-elif chains
                    if line.strip().startswith('elif') and i > 0:
                        # Check if this is part of a long if-elif chain
                        chain_length = self._count_if_elif_chain(lines, i)
                        if chain_length > 5:
                            violations.append({
                                "file": str(py_file.relative_to(self.project_root)),
                                "line": i + 1,
                                "code": line.strip(),
                                "type": "long_if_elif_chain",
                                "chain_length": chain_length
                            })
            
            except Exception as e:
                logger.warning(f"Could not analyze {py_file}: {e}")
        
        return violations
    
    def _find_factory_violations(self) -> List[Dict[str, Any]]:
        """Find non-extensible factory patterns."""
        violations = []
        
        for py_file in self.src_dir.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                tree = ast.parse(content)
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef) and 'factory' in node.name.lower():
                        # Check if factory has hard-coded types
                        for method in node.body:
                            if isinstance(method, ast.FunctionDef):
                                # Look for hard-coded type creation
                                for stmt in ast.walk(method):
                                    if isinstance(stmt, ast.Call):
                                        if isinstance(stmt.func, ast.Name) and stmt.func.id in ['str', 'int', 'float']:
                                            violations.append({
                                                "file": str(py_file.relative_to(self.project_root)),
                                                "class": node.name,
                                                "method": method.name
                                            })
            
            except Exception as e:
                logger.warning(f"Could not analyze {py_file}: {e}")
        
        return violations
    
    def _find_interface_violations(self) -> List[Dict[str, Any]]:
        """Find Liskov Substitution Principle violations."""
        violations = []
        
        # This would require more sophisticated analysis
        # For now, return placeholder structure
        return violations
    
    def _find_large_interfaces(self) -> List[Dict[str, Any]]:
        """Find large interfaces with too many methods."""
        large_interfaces = []
        
        for py_file in self.src_dir.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                tree = ast.parse(content)
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef):
                        # Check if it's an interface (has abstract methods)
                        abstract_methods = []
                        for method in node.body:
                            if isinstance(method, ast.FunctionDef):
                                if any(isinstance(decorator, ast.Name) and decorator.id == 'abstractmethod' 
                                      for decorator in method.decorator_list):
                                    abstract_methods.append(method.name)
                        
                        if len(abstract_methods) > 8:  # Large interface
                            large_interfaces.append({
                                "file": str(py_file.relative_to(self.project_root)),
                                "interface": node.name,
                                "methods": abstract_methods
                            })
            
            except Exception as e:
                logger.warning(f"Could not analyze {py_file}: {e}")
        
        return large_interfaces
    
    def _find_unused_interface_methods(self) -> List[Dict[str, Any]]:
        """Find interfaces with unused methods."""
        # This would require cross-file analysis
        # For now, return placeholder structure
        return []
    
    def _find_concrete_dependencies(self) -> List[Dict[str, Any]]:
        """Find direct dependencies on concrete classes."""
        violations = []
        
        for py_file in self.src_dir.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                tree = ast.parse(content)
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef):
                        # Look for direct instantiation of concrete classes
                        for method in node.body:
                            if isinstance(method, ast.FunctionDef):
                                for stmt in ast.walk(method):
                                    if isinstance(stmt, ast.Call):
                                        if isinstance(stmt.func, ast.Name):
                                            # Check if it's instantiating a concrete class
                                            if stmt.func.id in ['DuckDBDataGateway', 'Portfolio', 'OrderStateMachine']:
                                                violations.append({
                                                    "file": str(py_file.relative_to(self.project_root)),
                                                    "class": node.name,
                                                    "concrete_class": stmt.func.id
                                                })
            
            except Exception as e:
                logger.warning(f"Could not analyze {py_file}: {e}")
        
        return violations
    
    def _find_hard_coded_dependencies(self) -> List[Dict[str, Any]]:
        """Find hard-coded dependencies."""
        violations = []
        
        for py_file in self.src_dir.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Look for hard-coded paths, URLs, etc.
                if re.search(r'["\']/[^"\']*["\']', content):
                    violations.append({
                        "file": str(py_file.relative_to(self.project_root)),
                        "dependency": "hard_coded_path",
                        "severity": "medium"
                    })
            
            except Exception as e:
                logger.warning(f"Could not analyze {py_file}: {e}")
        
        return violations
    
    def _count_class_lines(self, content: str, class_node: ast.ClassDef) -> int:
        """Count lines in a class."""
        lines = content.split('\n')
        start_line = class_node.lineno - 1
        end_line = class_node.end_lineno - 1 if class_node.end_lineno else len(lines)
        return end_line - start_line + 1
    
    def _identify_responsibilities(self, methods: List[str]) -> List[str]:
        """Identify responsibilities based on method names."""
        responsibilities = []
        
        responsibility_patterns = {
            "data_access": ["save", "load", "query", "insert", "update", "delete", "fetch"],
            "business_logic": ["calculate", "process", "validate", "transform", "compute"],
            "presentation": ["render", "display", "format", "print", "show"],
            "infrastructure": ["connect", "disconnect", "initialize", "cleanup", "setup"],
            "validation": ["validate", "check", "verify", "assert", "test"],
            "communication": ["send", "receive", "notify", "broadcast", "publish"],
            "configuration": ["config", "setup", "configure", "init", "settings"]
        }
        
        for method in methods:
            method_lower = method.lower()
            for resp_type, patterns in responsibility_patterns.items():
                if any(pattern in method_lower for pattern in patterns):
                    if resp_type not in responsibilities:
                        responsibilities.append(resp_type)
        
        return responsibilities
    
    def _count_if_elif_chain(self, lines: List[str], start_index: int) -> int:
        """Count length of if-elif chain."""
        count = 1
        i = start_index - 1
        
        # Count backwards to find start of chain
        while i >= 0 and (lines[i].strip().startswith('if ') or lines[i].strip().startswith('elif ')):
            count += 1
            i -= 1
        
        return count
    
    def _generate_refactoring_plan(self):
        """Generate refactoring plan based on violations."""
        logger.info("📋 Generating refactoring plan...")
        
        # Plan for god classes
        for violation in self.violations["single_responsibility"]:
            if violation["type"] == "god_class":
                self.refactoring_plan.append({
                    "type": "break_down_god_class",
                    "file": violation["file"],
                    "class": violation["class"],
                    "action": f"Break down {violation['class']} into smaller, focused classes",
                    "priority": "high" if violation["severity"] == "high" else "medium"
                })
        
        # Plan for dependency inversion violations
        for violation in self.violations["dependency_inversion"]:
            if violation["type"] == "concrete_dependency":
                self.refactoring_plan.append({
                    "type": "inject_dependencies",
                    "file": violation["file"],
                    "class": violation["class"],
                    "action": f"Inject {violation['concrete_class']} through interface",
                    "priority": "high"
                })
    
    def _generate_compliance_report(self) -> Dict[str, Any]:
        """Generate comprehensive SOLID compliance report."""
        report = {
            "timestamp": datetime.now().isoformat(),
            "summary": {
                "total_violations": sum(len(violations) for violations in self.violations.values()),
                "by_principle": {principle: len(violations) for principle, violations in self.violations.items()},
                "severity_breakdown": self._calculate_severity_breakdown()
            },
            "violations": self.violations,
            "refactoring_plan": self.refactoring_plan,
            "recommendations": self._generate_recommendations()
        }
        
        # Save report
        report_file = self.project_root / "reports" / f"solid_compliance_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        report_file.parent.mkdir(exist_ok=True)
        
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"📄 SOLID compliance report saved to {report_file}")
        return report
    
    def _calculate_severity_breakdown(self) -> Dict[str, int]:
        """Calculate severity breakdown of violations."""
        severity_counts = {"high": 0, "medium": 0, "low": 0}
        
        for violations in self.violations.values():
            for violation in violations:
                severity = violation.get("severity", "medium")
                severity_counts[severity] += 1
        
        return severity_counts
    
    def _generate_recommendations(self) -> List[str]:
        """Generate refactoring recommendations."""
        recommendations = []
        
        if self.violations["single_responsibility"]:
            recommendations.append("Break down god classes into smaller, focused classes")
        
        if self.violations["dependency_inversion"]:
            recommendations.append("Inject dependencies through abstractions")
        
        if self.violations["open_closed"]:
            recommendations.append("Use factory patterns and strategy patterns for extensibility")
        
        if self.violations["interface_segregation"]:
            recommendations.append("Split large interfaces into focused, role-specific interfaces")
        
        return recommendations


def main():
    """Main entry point for SOLID compliance analyzer."""
    import argparse
    
    parser = argparse.ArgumentParser(description="SOLID Principles Compliance Analyzer")
    parser.add_argument("--project-root", type=Path, default=Path.cwd(), help="Project root directory")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run analysis
    analyzer = SOLIDComplianceAnalyzer(args.project_root)
    report = analyzer.analyze_solid_compliance()
    
    # Print summary
    summary = report["summary"]
    print(f"\n✅ SOLID compliance analysis completed:")
    print(f"   Total violations: {summary['total_violations']}")
    print(f"   High severity: {summary['severity_breakdown']['high']}")
    print(f"   Medium severity: {summary['severity_breakdown']['medium']}")
    print(f"   Low severity: {summary['severity_breakdown']['low']}")
    
    print(f"\n📋 Refactoring plan generated with {len(report['refactoring_plan'])} items")
    
    # Exit with appropriate code
    sys.exit(0 if summary['total_violations'] == 0 else 1)


if __name__ == "__main__":
    main()