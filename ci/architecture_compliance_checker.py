#!/usr/bin/env python3
"""
Architecture Compliance Checker
Verifies compliance with Clean Architecture, DDD, and Event-Driven patterns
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


class ArchitectureComplianceChecker:
    """Checks compliance with architectural patterns and principles."""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.src_dir = project_root / "src"
        
        # Define architectural layers
        self.layers = {
            "domain": ["src/domain/"],
            "application": ["src/application/"],
            "infrastructure": ["src/infrastructure/"],
            "adapters": ["src/adapters/"],
            "presentation": ["src/presentation/"]
        }
        
        # Define dependency rules (what can depend on what)
        self.dependency_rules = {
            "domain": [],  # Domain should not depend on anything
            "application": ["domain"],  # Application can depend on domain
            "infrastructure": ["domain", "application"],  # Infrastructure can depend on domain and application
            "adapters": ["domain", "application", "infrastructure"],  # Adapters can depend on all
            "presentation": ["domain", "application"]  # Presentation can depend on domain and application
        }
        
        self.violations = {
            "clean_architecture": [],
            "ddd_compliance": [],
            "event_driven": [],
            "dependency_violations": []
        }
    
    def check_architecture_compliance(self) -> Dict[str, Any]:
        """Check overall architecture compliance."""
        logger.info("🏗️ Checking architecture compliance...")
        
        # Check Clean Architecture compliance
        self._check_clean_architecture()
        
        # Check DDD compliance
        self._check_ddd_compliance()
        
        # Check Event-Driven Architecture
        self._check_event_driven_architecture()
        
        # Check dependency violations
        self._check_dependency_violations()
        
        # Generate compliance report
        report = self._generate_compliance_report()
        
        logger.info("✅ Architecture compliance check completed")
        return report
    
    def _check_clean_architecture(self):
        """Check Clean Architecture compliance."""
        logger.info("🧹 Checking Clean Architecture compliance...")
        
        # Check layer separation
        layer_violations = self._check_layer_separation()
        self.violations["clean_architecture"].extend(layer_violations)
        
        # Check dependency direction
        dependency_violations = self._check_dependency_direction()
        self.violations["clean_architecture"].extend(dependency_violations)
    
    def _check_ddd_compliance(self):
        """Check Domain-Driven Design compliance."""
        logger.info("🎯 Checking DDD compliance...")
        
        # Check domain purity
        domain_purity_violations = self._check_domain_purity()
        self.violations["ddd_compliance"].extend(domain_purity_violations)
        
        # Check bounded contexts
        bounded_context_violations = self._check_bounded_contexts()
        self.violations["ddd_compliance"].extend(bounded_context_violations)
        
        # Check aggregate design
        aggregate_violations = self._check_aggregate_design()
        self.violations["ddd_compliance"].extend(aggregate_violations)
    
    def _check_event_driven_architecture(self):
        """Check Event-Driven Architecture compliance."""
        logger.info("⚡ Checking Event-Driven Architecture compliance...")
        
        # Check event design
        event_design_violations = self._check_event_design()
        self.violations["event_driven"].extend(event_design_violations)
        
        # Check CQRS implementation
        cqrs_violations = self._check_cqrs_implementation()
        self.violations["event_driven"].extend(cqrs_violations)
        
        # Check event bus
        event_bus_violations = self._check_event_bus()
        self.violations["event_driven"].extend(event_bus_violations)
    
    def _check_dependency_violations(self):
        """Check for dependency violations."""
        logger.info("🔗 Checking dependency violations...")
        
        # Check circular dependencies
        circular_deps = self._find_circular_dependencies()
        self.violations["dependency_violations"].extend(circular_deps)
        
        # Check layer violations
        layer_violations = self._find_layer_violations()
        self.violations["dependency_violations"].extend(layer_violations)
    
    def _check_layer_separation(self) -> List[Dict[str, Any]]:
        """Check if layers are properly separated."""
        violations = []
        
        # Check if files are in correct layers
        for layer_name, layer_paths in self.layers.items():
            for layer_path in layer_paths:
                layer_dir = self.project_root / layer_path
                if layer_dir.exists():
                    for py_file in layer_dir.rglob("*.py"):
                        if self._file_has_wrong_layer_concerns(py_file, layer_name):
                            violations.append({
                                "type": "wrong_layer_concerns",
                                "file": str(py_file.relative_to(self.project_root)),
                                "layer": layer_name,
                                "severity": "medium"
                            })
        
        return violations
    
    def _check_dependency_direction(self) -> List[Dict[str, Any]]:
        """Check if dependencies follow correct direction."""
        violations = []
        
        # Check imports between layers
        for py_file in self.src_dir.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                tree = ast.parse(content)
                file_layer = self._get_file_layer(py_file)
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.ImportFrom):
                        import_layer = self._get_import_layer(node.module)
                        if import_layer and not self._is_dependency_allowed(file_layer, import_layer):
                            violations.append({
                                "type": "dependency_direction_violation",
                                "file": str(py_file.relative_to(self.project_root)),
                                "from_layer": file_layer,
                                "to_layer": import_layer,
                                "import": node.module,
                                "severity": "high"
                            })
            
            except Exception as e:
                logger.warning(f"Could not analyze {py_file}: {e}")
        
        return violations
    
    def _check_domain_purity(self) -> List[Dict[str, Any]]:
        """Check if domain layer is pure (no infrastructure dependencies)."""
        violations = []
        
        domain_dir = self.project_root / "src" / "domain"
        if domain_dir.exists():
            for py_file in domain_dir.rglob("*.py"):
                try:
                    with open(py_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Check for infrastructure imports
                    infrastructure_imports = self._find_infrastructure_imports(content)
                    if infrastructure_imports:
                        violations.append({
                            "type": "domain_purity_violation",
                            "file": str(py_file.relative_to(self.project_root)),
                            "infrastructure_imports": infrastructure_imports,
                            "severity": "high"
                        })
                
                except Exception as e:
                    logger.warning(f"Could not analyze {py_file}: {e}")
        
        return violations
    
    def _check_bounded_contexts(self) -> List[Dict[str, Any]]:
        """Check bounded context boundaries."""
        violations = []
        
        # Check for cross-context dependencies
        contexts = ["trading", "portfolio", "risk", "market_data", "execution"]
        
        for context in contexts:
            context_dir = self.project_root / "src" / "domain" / context
            if context_dir.exists():
                for py_file in context_dir.rglob("*.py"):
                    try:
                        with open(py_file, 'r', encoding='utf-8') as f:
                            content = f.read()
                        
                        # Check for imports from other contexts
                        other_context_imports = self._find_other_context_imports(content, context, contexts)
                        if other_context_imports:
                            violations.append({
                                "type": "bounded_context_violation",
                                "file": str(py_file.relative_to(self.project_root)),
                                "context": context,
                                "other_context_imports": other_context_imports,
                                "severity": "medium"
                            })
                    
                    except Exception as e:
                        logger.warning(f"Could not analyze {py_file}: {e}")
        
        return violations
    
    def _check_aggregate_design(self) -> List[Dict[str, Any]]:
        """Check aggregate design compliance."""
        violations = []
        
        # Check for direct entity manipulation
        for py_file in self.src_dir.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Look for direct entity field access
                if re.search(r'\._[a-zA-Z_]+', content):  # Direct access to private fields
                    violations.append({
                        "type": "direct_entity_manipulation",
                        "file": str(py_file.relative_to(self.project_root)),
                        "severity": "medium"
                    })
            
            except Exception as e:
                logger.warning(f"Could not analyze {py_file}: {e}")
        
        return violations
    
    def _check_event_design(self) -> List[Dict[str, Any]]:
        """Check event design compliance."""
        violations = []
        
        # Check for proper event structure
        events_dir = self.project_root / "src" / "domain" / "events"
        if events_dir.exists():
            for py_file in events_dir.rglob("*.py"):
                try:
                    with open(py_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Check if events are properly structured
                    if not self._is_proper_event_class(content):
                        violations.append({
                            "type": "improper_event_design",
                            "file": str(py_file.relative_to(self.project_root)),
                            "severity": "medium"
                        })
                
                except Exception as e:
                    logger.warning(f"Could not analyze {py_file}: {e}")
        
        return violations
    
    def _check_cqrs_implementation(self) -> List[Dict[str, Any]]:
        """Check CQRS implementation."""
        violations = []
        
        # Check for command/query separation
        commands_dir = self.project_root / "src" / "application" / "commands"
        queries_dir = self.project_root / "src" / "application" / "queries"
        
        if commands_dir.exists() and queries_dir.exists():
            # Check if commands and queries are properly separated
            pass  # Implementation would check for proper separation
        
        return violations
    
    def _check_event_bus(self) -> List[Dict[str, Any]]:
        """Check event bus implementation."""
        violations = []
        
        # Check for single event bus implementation
        event_bus_files = list(self.src_dir.rglob("*event_bus*.py"))
        
        if len(event_bus_files) > 1:
            violations.append({
                "type": "multiple_event_bus_implementations",
                "files": [str(f.relative_to(self.project_root)) for f in event_bus_files],
                "severity": "high"
            })
        
        return violations
    
    def _find_circular_dependencies(self) -> List[Dict[str, Any]]:
        """Find circular dependencies."""
        violations = []
        
        # This would require more sophisticated analysis
        # For now, return placeholder structure
        return violations
    
    def _find_layer_violations(self) -> List[Dict[str, Any]]:
        """Find layer violations."""
        violations = []
        
        # Check for imports that violate layer rules
        for py_file in self.src_dir.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                tree = ast.parse(content)
                file_layer = self._get_file_layer(py_file)
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.ImportFrom):
                        import_layer = self._get_import_layer(node.module)
                        if import_layer and not self._is_dependency_allowed(file_layer, import_layer):
                            violations.append({
                                "type": "layer_violation",
                                "file": str(py_file.relative_to(self.project_root)),
                                "from_layer": file_layer,
                                "to_layer": import_layer,
                                "severity": "high"
                            })
            
            except Exception as e:
                logger.warning(f"Could not analyze {py_file}: {e}")
        
        return violations
    
    def _file_has_wrong_layer_concerns(self, file_path: Path, layer_name: str) -> bool:
        """Check if file has concerns that don't belong to its layer."""
        # This would check file content for layer-appropriate concerns
        return False
    
    def _get_file_layer(self, file_path: Path) -> Optional[str]:
        """Get the architectural layer for a file."""
        file_str = str(file_path)
        for layer_name, layer_paths in self.layers.items():
            for layer_path in layer_paths:
                if layer_path in file_str:
                    return layer_name
        return None
    
    def _get_import_layer(self, module_name: str) -> Optional[str]:
        """Get the architectural layer for an import."""
        if not module_name:
            return None
        
        for layer_name, layer_paths in self.layers.items():
            for layer_path in layer_paths:
                if module_name.startswith(layer_path.replace("src/", "")):
                    return layer_name
        return None
    
    def _is_dependency_allowed(self, from_layer: str, to_layer: str) -> bool:
        """Check if dependency from one layer to another is allowed."""
        if from_layer not in self.dependency_rules:
            return False
        
        return to_layer in self.dependency_rules[from_layer]
    
    def _find_infrastructure_imports(self, content: str) -> List[str]:
        """Find infrastructure imports in content."""
        infrastructure_imports = []
        
        # Look for infrastructure-related imports
        if "infrastructure" in content or "database" in content or "external" in content:
            # Parse imports more carefully
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom):
                    if node.module and ("infrastructure" in node.module or "database" in node.module):
                        infrastructure_imports.append(node.module)
        
        return infrastructure_imports
    
    def _find_other_context_imports(self, content: str, current_context: str, all_contexts: List[str]) -> List[str]:
        """Find imports from other contexts."""
        other_context_imports = []
        
        for context in all_contexts:
            if context != current_context and context in content:
                other_context_imports.append(context)
        
        return other_context_imports
    
    def _is_proper_event_class(self, content: str) -> bool:
        """Check if content represents a proper event class."""
        # Check for event-like structure
        return "Event" in content and ("@dataclass" in content or "class" in content)
    
    def _generate_compliance_report(self) -> Dict[str, Any]:
        """Generate comprehensive compliance report."""
        report = {
            "timestamp": datetime.now().isoformat(),
            "summary": {
                "total_violations": sum(len(violations) for violations in self.violations.values()),
                "by_category": {category: len(violations) for category, violations in self.violations.items()},
                "severity_breakdown": self._calculate_severity_breakdown()
            },
            "violations": self.violations,
            "recommendations": self._generate_recommendations(),
            "compliance_score": self._calculate_compliance_score()
        }
        
        # Save report
        report_file = self.project_root / "reports" / f"architecture_compliance_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        report_file.parent.mkdir(exist_ok=True)
        
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"📄 Architecture compliance report saved to {report_file}")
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
        """Generate architectural recommendations."""
        recommendations = []
        
        if self.violations["clean_architecture"]:
            recommendations.append("Fix Clean Architecture violations - ensure proper layer separation")
        
        if self.violations["ddd_compliance"]:
            recommendations.append("Improve DDD compliance - maintain domain purity and bounded contexts")
        
        if self.violations["event_driven"]:
            recommendations.append("Standardize event-driven architecture - implement proper event design")
        
        if self.violations["dependency_violations"]:
            recommendations.append("Resolve dependency violations - eliminate circular dependencies")
        
        return recommendations
    
    def _calculate_compliance_score(self) -> float:
        """Calculate overall compliance score."""
        total_violations = sum(len(violations) for violations in self.violations.values())
        
        # Simple scoring - in practice, you'd want more sophisticated scoring
        if total_violations == 0:
            return 100.0
        elif total_violations < 10:
            return 90.0
        elif total_violations < 25:
            return 75.0
        elif total_violations < 50:
            return 60.0
        else:
            return 40.0


def main():
    """Main entry point for architecture compliance checker."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Architecture Compliance Checker")
    parser.add_argument("--project-root", type=Path, default=Path.cwd(), help="Project root directory")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run compliance check
    checker = ArchitectureComplianceChecker(args.project_root)
    report = checker.check_architecture_compliance()
    
    # Print summary
    summary = report["summary"]
    print(f"\n✅ Architecture compliance check completed:")
    print(f"   Compliance score: {report['compliance_score']:.1f}%")
    print(f"   Total violations: {summary['total_violations']}")
    print(f"   High severity: {summary['severity_breakdown']['high']}")
    print(f"   Medium severity: {summary['severity_breakdown']['medium']}")
    print(f"   Low severity: {summary['severity_breakdown']['low']}")
    
    # Exit with appropriate code
    sys.exit(0 if report['compliance_score'] >= 80 else 1)


if __name__ == "__main__":
    main()