#!/usr/bin/env python3
"""
Comprehensive CI Test Runner
Single endpoint to run all tests and generate comprehensive reports
"""

import os
import sys
import subprocess
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# from src.config.settings import Settings  # Not available

logger = logging.getLogger(__name__)


class CITestRunner:
    """Comprehensive CI test runner with reporting capabilities."""
    
    def __init__(self, project_root: Optional[Path] = None):
        self.project_root = project_root or Path(__file__).parent.parent
        self.reports_dir = self.project_root / "reports"
        self.reports_dir.mkdir(exist_ok=True)
        
        # Initialize results storage
        self.results = {
            "timestamp": datetime.now().isoformat(),
            "categories": {},
            "summary": {},
            "coverage": {},
            "architecture_compliance": {}
        }
        
        # Test categories
        self.test_categories = {
            "unit": {
                "path": "tests/domain",
                "description": "Domain unit tests (entities, value objects, services)",
                "markers": ["unit"],
                "timeout": 300
            },
            "integration": {
                "path": "tests",
                "description": "Integration tests",
                "markers": ["integration"],
                "timeout": 600
            },
            "e2e": {
                "path": "tests/e2e",
                "description": "End-to-end tests with real data",
                "markers": ["real_data"],
                "timeout": 1800
            },
            "contracts": {
                "path": "tests/domain/value_objects",
                "description": "Contract and value object tests",
                "markers": ["contracts"],
                "timeout": 300
            },
            "architecture": {
                "path": "tests",
                "description": "Architecture compliance tests",
                "markers": ["architecture"],
                "timeout": 600
            }
        }
        
    
    def run_all_tests(self) -> Dict[str, Any]:
        """Run all test categories and generate comprehensive reports."""
        logger.info("🚀 Starting comprehensive CI test run...")
        
        start_time = time.time()
        
        # Run each test category
        for category, config in self.test_categories.items():
            logger.info(f"📋 Running {category} tests: {config['description']}")
            self.results["categories"][category] = self._run_test_category(category, config)
        
        # Generate coverage report
        logger.info("📊 Generating coverage report...")
        self.results["coverage"] = self._generate_coverage_report()
        
        # Generate architecture compliance report
        logger.info("🏗️ Generating architecture compliance report...")
        self.results["architecture_compliance"] = self._generate_architecture_compliance_report()
        
        # Generate summary
        self.results["summary"] = self._generate_summary()
        
        # Save results
        self._save_results()
        
        total_time = time.time() - start_time
        logger.info(f"✅ CI test run completed in {total_time:.2f}s")
        
        return self.results
    
    def _run_test_category(self, category: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Run a specific test category."""
        start_time = time.time()
        
        try:
            # Build pytest command
            cmd = [
                "python", "-m", "pytest",
                config["path"],
                "-v",
                "--tb=short",
                "--disable-warnings",
                f"--timeout={config['timeout']}",
                "--cov=src",
                "--cov-report=json",
                "--cov-report=term-missing",
                "--cov-report=html:htmlcov",
                "--junitxml=reports/junit.xml"
            ]
            
            # Add markers if specified
            if config["markers"]:
                markers = " or ".join(config["markers"])
                cmd.extend(["-m", markers])
            
            # Run tests
            result = subprocess.run(
                cmd,
                cwd=self.project_root,
                capture_output=True,
                text=True,
                timeout=config["timeout"] + 60  # Add buffer
            )
            
            execution_time = time.time() - start_time
            
            return {
                "status": "passed" if result.returncode == 0 else "failed",
                "return_code": result.returncode,
                "execution_time": execution_time,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "tests_run": self._extract_test_count(result.stdout),
                "tests_passed": self._extract_passed_count(result.stdout),
                "tests_failed": self._extract_failed_count(result.stdout)
            }
            
        except subprocess.TimeoutExpired:
            return {
                "status": "timeout",
                "return_code": -1,
                "execution_time": config["timeout"] + 60,
                "stdout": "",
                "stderr": f"Test category {category} timed out after {config['timeout']}s",
                "tests_run": 0,
                "tests_passed": 0,
                "tests_failed": 0
            }
        except Exception as e:
            return {
                "status": "error",
                "return_code": -1,
                "execution_time": time.time() - start_time,
                "stdout": "",
                "stderr": str(e),
                "tests_run": 0,
                "tests_passed": 0,
                "tests_failed": 0
            }
    
    def _generate_coverage_report(self) -> Dict[str, Any]:
        """Generate comprehensive coverage report."""
        try:
            # Read coverage JSON if exists
            coverage_file = self.project_root / "coverage.json"
            if coverage_file.exists():
                with open(coverage_file) as f:
                    coverage_data = json.load(f)
                
                return {
                    "overall_coverage": coverage_data.get("totals", {}).get("percent_covered", 0),
                    "lines_covered": coverage_data.get("totals", {}).get("covered_lines", 0),
                    "lines_total": coverage_data.get("totals", {}).get("num_statements", 0),
                    "files_covered": len([f for f in coverage_data.get("files", {}).values() 
                                        if f.get("summary", {}).get("percent_covered", 0) > 0]),
                    "files_total": len(coverage_data.get("files", {})),
                    "detailed": coverage_data.get("files", {})
                }
            else:
                return {"error": "Coverage data not available"}
                
        except Exception as e:
            return {"error": f"Failed to generate coverage report: {str(e)}"}
    
    def _generate_architecture_compliance_report(self) -> Dict[str, Any]:
        """Generate architecture compliance report."""
        compliance_report = {
            "solid_principles": self._check_solid_compliance(),
            "ddd_compliance": self._check_ddd_compliance(),
            "event_driven_compliance": self._check_event_driven_compliance(),
            "code_smells": self._check_code_smells(),
            "dependency_analysis": self._analyze_dependencies()
        }
        
        return compliance_report
    
    def _check_solid_compliance(self) -> Dict[str, Any]:
        """Check SOLID principles compliance."""
        # This would analyze the codebase for SOLID violations
        # For now, return a placeholder structure
        return {
            "single_responsibility": {
                "status": "needs_analysis",
                "violations": [],
                "score": 0
            },
            "open_closed": {
                "status": "needs_analysis", 
                "violations": [],
                "score": 0
            },
            "liskov_substitution": {
                "status": "needs_analysis",
                "violations": [],
                "score": 0
            },
            "interface_segregation": {
                "status": "needs_analysis",
                "violations": [],
                "score": 0
            },
            "dependency_inversion": {
                "status": "needs_analysis",
                "violations": [],
                "score": 0
            }
        }
    
    def _check_ddd_compliance(self) -> Dict[str, Any]:
        """Check Domain-Driven Design compliance."""
        return {
            "domain_purity": {
                "status": "needs_analysis",
                "violations": [],
                "score": 0
            },
            "bounded_contexts": {
                "status": "needs_analysis",
                "violations": [],
                "score": 0
            },
            "aggregate_design": {
                "status": "needs_analysis",
                "violations": [],
                "score": 0
            }
        }
    
    def _check_event_driven_compliance(self) -> Dict[str, Any]:
        """Check event-driven architecture compliance."""
        return {
            "event_design": {
                "status": "needs_analysis",
                "violations": [],
                "score": 0
            },
            "cqrs_implementation": {
                "status": "needs_analysis",
                "violations": [],
                "score": 0
            },
            "event_bus": {
                "status": "needs_analysis",
                "violations": [],
                "score": 0
            }
        }
    
    def _check_code_smells(self) -> Dict[str, Any]:
        """Check for code smells."""
        return {
            "god_classes": {
                "status": "needs_analysis",
                "violations": [],
                "score": 0
            },
            "duplicate_code": {
                "status": "needs_analysis",
                "violations": [],
                "score": 0
            },
            "long_parameter_lists": {
                "status": "needs_analysis",
                "violations": [],
                "score": 0
            },
            "shotgun_surgery": {
                "status": "needs_analysis",
                "violations": [],
                "score": 0
            }
        }
    
    def _analyze_dependencies(self) -> Dict[str, Any]:
        """Analyze project dependencies."""
        return {
            "circular_dependencies": {
                "status": "needs_analysis",
                "violations": [],
                "score": 0
            },
            "dependency_violations": {
                "status": "needs_analysis",
                "violations": [],
                "score": 0
            }
        }
    
    def _generate_summary(self) -> Dict[str, Any]:
        """Generate test run summary."""
        total_tests = sum(cat.get("tests_run", 0) for cat in self.results["categories"].values())
        total_passed = sum(cat.get("tests_passed", 0) for cat in self.results["categories"].values())
        total_failed = sum(cat.get("tests_failed", 0) for cat in self.results["categories"].values())
        
        categories_passed = sum(1 for cat in self.results["categories"].values() 
                              if cat.get("status") == "passed")
        total_categories = len(self.results["categories"])
        
        return {
            "total_tests": total_tests,
            "tests_passed": total_passed,
            "tests_failed": total_failed,
            "test_success_rate": (total_passed / total_tests * 100) if total_tests > 0 else 0,
            "categories_passed": categories_passed,
            "total_categories": total_categories,
            "category_success_rate": (categories_passed / total_categories * 100) if total_categories > 0 else 0,
            "overall_status": "passed" if total_failed == 0 and categories_passed == total_categories else "failed"
        }
    
    def _extract_test_count(self, output: str) -> int:
        """Extract total test count from pytest output."""
        # Simple extraction - could be improved with regex
        lines = output.split('\n')
        for line in lines:
            if 'collected' in line and 'item' in line:
                try:
                    return int(line.split()[1])
                except (IndexError, ValueError):
                    pass
        return 0
    
    def _extract_passed_count(self, output: str) -> int:
        """Extract passed test count from pytest output."""
        lines = output.split('\n')
        for line in lines:
            if 'passed' in line and ('failed' in line or 'warnings' in line):
                try:
                    return int(line.split()[0])
                except (IndexError, ValueError):
                    pass
        return 0
    
    def _extract_failed_count(self, output: str) -> int:
        """Extract failed test count from pytest output."""
        lines = output.split('\n')
        for line in lines:
            if 'failed' in line:
                try:
                    parts = line.split()
                    for i, part in enumerate(parts):
                        if part == 'failed':
                            return int(parts[i-1])
                except (IndexError, ValueError):
                    pass
        return 0
    
    def _save_results(self):
        """Save test results to files."""
        # Save JSON results
        results_file = self.reports_dir / f"ci_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(results_file, 'w') as f:
            json.dump(self.results, f, indent=2)
        
        # Save summary report
        summary_file = self.reports_dir / f"ci_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(summary_file, 'w') as f:
            f.write(self._generate_text_summary())
        
        logger.info(f"📄 Results saved to {results_file}")
        logger.info(f"📄 Summary saved to {summary_file}")
    
    def _generate_text_summary(self) -> str:
        """Generate human-readable text summary."""
        summary = self.results["summary"]
        
        report = f"""
COMPREHENSIVE CI TEST REPORT
============================
Timestamp: {self.results['timestamp']}

OVERALL SUMMARY
---------------
Status: {summary['overall_status'].upper()}
Total Tests: {summary['total_tests']}
Passed: {summary['tests_passed']}
Failed: {summary['tests_failed']}
Success Rate: {summary['test_success_rate']:.1f}%

Categories: {summary['categories_passed']}/{summary['total_categories']} passed
Category Success Rate: {summary['category_success_rate']:.1f}%

TEST CATEGORIES
---------------
"""
        
        for category, result in self.results["categories"].items():
            report += f"""
{category.upper()}:
  Status: {result['status']}
  Tests: {result['tests_run']} (Passed: {result['tests_passed']}, Failed: {result['tests_failed']})
  Execution Time: {result['execution_time']:.2f}s
"""
        
        if "coverage" in self.results and "overall_coverage" in self.results["coverage"]:
            coverage = self.results["coverage"]
            report += f"""
COVERAGE REPORT
---------------
Overall Coverage: {coverage.get('overall_coverage', 0):.1f}%
Lines Covered: {coverage.get('lines_covered', 0)}/{coverage.get('lines_total', 0)}
Files Covered: {coverage.get('files_covered', 0)}/{coverage.get('files_total', 0)}
"""
        
        return report


def main():
    """Main entry point for CI test runner."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Comprehensive CI Test Runner")
    parser.add_argument("--project-root", type=Path, help="Project root directory")
    parser.add_argument("--category", choices=["unit", "integration", "e2e", "contracts", "architecture", "all"],
                       default="all", help="Test category to run")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run tests
    runner = CITestRunner(args.project_root)
    
    if args.category == "all":
        results = runner.run_all_tests()
    else:
        # Run specific category
        config = runner.test_categories[args.category]
        category_result = runner._run_test_category(args.category, config)
        runner.results["categories"][args.category] = category_result
        runner.results["summary"] = runner._generate_summary()
        runner._save_results()
        results = runner.results
    
    # Exit with appropriate code
    overall_status = results.get("summary", {}).get("overall_status", "failed")
    sys.exit(0 if overall_status == "passed" else 1)


if __name__ == "__main__":
    main()