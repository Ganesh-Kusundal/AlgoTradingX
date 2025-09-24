#!/usr/bin/env python3
"""
Comprehensive Duplicate File Cleanup Script
Identifies and removes duplicate/legacy files as per the cleanup plan
"""

import os
import sys
import shutil
import hashlib
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional, Any
import logging
import json
from datetime import datetime

logger = logging.getLogger(__name__)


class DuplicateCleanup:
    """Handles identification and cleanup of duplicate/legacy files."""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.backup_dir = project_root / "archive" / "cleanup_backup"
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Files to remove (based on analysis)
        self.files_to_remove = {
            # Root level test files
            "root_test_files": [
                "test_all_separation.py",
                "test_configuration_separation_simple.py", 
                "test_configuration_separation.py",
                "test_presentation_separation_simple.py",
                "test_presentation_separation.py"
            ],
            
            # Legacy demo files (keep only essential ones)
            "legacy_demos": [
                "demos/demo_centralized_db.py",
                "demos/example_centralized_db.py",
                "demos/example_mac_backtest.py",
                "demos/example_unified_engine.py",
                "demos/hive_trading_system_demo.py"
            ],
            
            # Duplicate strategy implementations
            "duplicate_strategies": [
                "src/domain/services/trading/ma_crossover_unified.py",  # Keep ma_crossover_strategy.py
            ],
            
            # Duplicate portfolio implementations
            "duplicate_portfolios": [
                "src/domain/entities/portfolio/portfolio_separated.py",  # Keep portfolio.py
            ],
            
            # Legacy documentation
            "legacy_docs": [
                "docs/development/archive/",
            ]
        }
        
        # Directories to clean up
        self.directories_to_clean = {
            "scripts_cleanup": "scripts/",  # Remove 80+ duplicate/legacy scripts
            "archive_cleanup": "archive/",  # Legacy database implementations
            "demos_cleanup": "demos/",      # Old demo files
        }
        
        self.cleanup_log = []
    
    def run_comprehensive_cleanup(self) -> Dict[str, Any]:
        """Run comprehensive cleanup of duplicate and legacy files."""
        logger.info("🧹 Starting comprehensive duplicate cleanup...")
        
        results = {
            "timestamp": datetime.now().isoformat(),
            "files_removed": [],
            "directories_cleaned": [],
            "backups_created": [],
            "errors": [],
            "summary": {}
        }
        
        try:
            # Phase 1: Remove specific duplicate files
            logger.info("📁 Phase 1: Removing duplicate files...")
            for category, files in self.files_to_remove.items():
                for file_path in files:
                    if self._remove_file(file_path, category, results):
                        logger.info(f"✅ Removed {file_path}")
                    else:
                        logger.warning(f"⚠️ Could not remove {file_path}")
            
            # Phase 2: Clean up directories
            logger.info("📂 Phase 2: Cleaning up directories...")
            for category, dir_path in self.directories_to_clean.items():
                if self._cleanup_directory(dir_path, category, results):
                    logger.info(f"✅ Cleaned up {dir_path}")
                else:
                    logger.warning(f"⚠️ Could not clean up {dir_path}")
            
            # Phase 3: Identify and consolidate duplicate implementations
            logger.info("🔄 Phase 3: Consolidating duplicate implementations...")
            self._consolidate_duplicate_implementations(results)
            
            # Phase 4: Generate cleanup report
            logger.info("📊 Phase 4: Generating cleanup report...")
            self._generate_cleanup_report(results)
            
            logger.info("✅ Comprehensive cleanup completed successfully")
            
        except Exception as e:
            logger.error(f"❌ Cleanup failed: {str(e)}")
            results["errors"].append(str(e))
        
        return results
    
    def _remove_file(self, file_path: str, category: str, results: Dict[str, Any]) -> bool:
        """Remove a specific file with backup."""
        try:
            full_path = self.project_root / file_path
            
            if not full_path.exists():
                logger.warning(f"File {file_path} does not exist, skipping")
                return False
            
            # Create backup
            backup_path = self.backup_dir / category / file_path
            backup_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(full_path, backup_path)
            results["backups_created"].append(str(backup_path))
            
            # Remove file
            full_path.unlink()
            results["files_removed"].append(file_path)
            
            self.cleanup_log.append(f"Removed {file_path} (backed up to {backup_path})")
            return True
            
        except Exception as e:
            logger.error(f"Failed to remove {file_path}: {str(e)}")
            results["errors"].append(f"Failed to remove {file_path}: {str(e)}")
            return False
    
    def _cleanup_directory(self, dir_path: str, category: str, results: Dict[str, Any]) -> bool:
        """Clean up a directory by removing legacy files."""
        try:
            full_path = self.project_root / dir_path
            
            if not full_path.exists():
                logger.warning(f"Directory {dir_path} does not exist, skipping")
                return False
            
            # Get list of files to remove from directory
            files_to_remove = self._get_legacy_files_in_directory(dir_path)
            
            removed_count = 0
            for file_name in files_to_remove:
                file_path = full_path / file_name
                if file_path.exists():
                    # Create backup
                    backup_path = self.backup_dir / category / dir_path / file_name
                    backup_path.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(file_path, backup_path)
                    results["backups_created"].append(str(backup_path))
                    
                    # Remove file
                    file_path.unlink()
                    removed_count += 1
                    self.cleanup_log.append(f"Removed {file_path} (backed up to {backup_path})")
            
            if removed_count > 0:
                results["directories_cleaned"].append(f"{dir_path} ({removed_count} files)")
                logger.info(f"Removed {removed_count} legacy files from {dir_path}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to cleanup directory {dir_path}: {str(e)}")
            results["errors"].append(f"Failed to cleanup directory {dir_path}: {str(e)}")
            return False
    
    def _get_legacy_files_in_directory(self, dir_path: str) -> List[str]:
        """Get list of legacy files to remove from a directory."""
        legacy_patterns = {
            "scripts/": [
                # Legacy analysis scripts
                "analyze_*.py",
                "benchmark_*.py", 
                "check_*.py",
                "cleanup_*.py",
                "convert_*.py",
                "count_*.py",
                "create_*.py",
                "debug_*.py",
                "diagnose_*.py",
                "example_*.py",
                "fix_*.py",
                "get_*.py",
                "improved_*.py",
                "manage_*.py",
                "migrate_*.py",
                "performance_*.py",
                "query_*.py",
                "repair_*.py",
                "resample_*.py",
                "run_*.py",
                "setup_*.py",
                "simple_*.py",
                "start_*.py",
                "symbol_*.py",
                "temp_*.py",
                "test_*.py",
                "validate_*.py",
                "verify_*.py",
                "working_*.py",
                
                # Specific legacy files
                "advanced_hive_queries.py",
                "alternative_scanner_queries.py",
                "cli.py",
                "complete_data_loader.py",
                "complete_workflow_demo.py",
                "comprehensive_data_analysis.py",
                "comprehensive_real_data_tests.py",
                "comprehensive_validation.py",
                "comprehensive_yearly_analysis.py",
                "dashboard_server.py",
                "dashboard.py",
                "data_accuracy_validation.py",
                "data_gap_analysis.py",
                "demo_scanners.py",
                "dependency_analyzer.py",
                "disk_cleanup_plan.py",
                "end_to_end_demo.py",
                "executive_summary.py",
                "fast_resample_2025.py",
                "final_end_to_end_system_demo.py",
                "final_fixed_system_summary.py",
                "final_implementation_plan.py",
                "final_verification_report_fixed.py",
                "gap_analysis_fixed.py",
                "hive_conversion.log",
                "hive_performance_test.py",
                "intraday_scanning_speed_test.py",
                "logging_config.py",
                "main.py",
                "monitoring.py",
                "quick_parity_check.sh",
                "scanner_data_verification.py",
                "scanner_hive_queries.py",
                "system_demo.py",
                "system_workflow_summary.py"
            ],
            
            "demos/": [
                # Keep only essential demos
                "demo_centralized_db.py",
                "example_centralized_db.py", 
                "example_mac_backtest.py",
                "example_unified_engine.py",
                "hive_trading_system_demo.py"
            ]
        }
        
        return legacy_patterns.get(dir_path, [])
    
    def _consolidate_duplicate_implementations(self, results: Dict[str, Any]):
        """Consolidate duplicate implementations."""
        logger.info("🔄 Consolidating duplicate implementations...")
        
        # Strategy consolidation
        self._consolidate_strategies(results)
        
        # Portfolio consolidation  
        self._consolidate_portfolios(results)
        
        # Database manager consolidation
        self._consolidate_database_managers(results)
        
        # Event engine consolidation
        self._consolidate_event_engines(results)
    
    def _consolidate_strategies(self, results: Dict[str, Any]):
        """Consolidate duplicate strategy implementations."""
        logger.info("📈 Consolidating strategy implementations...")
        
        # MA Crossover strategies
        ma_crossover_files = [
            "src/domain/services/trading/ma_crossover_strategy.py",
            "src/domain/services/trading/ma_crossover_unified.py"
        ]
        
        # Keep the main implementation, remove duplicates
        main_file = None
        for file_path in ma_crossover_files:
            full_path = self.project_root / file_path
            if full_path.exists():
                if main_file is None:
                    main_file = file_path
                else:
                    # Remove duplicate
                    if self._remove_file(file_path, "duplicate_strategies", results):
                        logger.info(f"✅ Consolidated MA crossover strategy: kept {main_file}, removed {file_path}")
    
    def _consolidate_portfolios(self, results: Dict[str, Any]):
        """Consolidate duplicate portfolio implementations."""
        logger.info("💼 Consolidating portfolio implementations...")
        
        portfolio_files = [
            "src/domain/entities/portfolio/portfolio.py",
            "src/domain/entities/portfolio/portfolio_separated.py",
            "src/domain/entities/portfolio/production_portfolio.py"
        ]
        
        # Keep the main implementation, consolidate others
        main_file = "src/domain/entities/portfolio/portfolio.py"
        for file_path in portfolio_files:
            if file_path != main_file:
                full_path = self.project_root / file_path
                if full_path.exists():
                    # Backup and remove duplicate
                    if self._remove_file(file_path, "duplicate_portfolios", results):
                        logger.info(f"✅ Consolidated portfolio: kept {main_file}, removed {file_path}")
    
    def _consolidate_database_managers(self, results: Dict[str, Any]):
        """Consolidate duplicate database managers."""
        logger.info("🗄️ Consolidating database managers...")
        
        # Database managers are already consolidated in archive/database_legacy/
        # Just ensure we're using the single source of truth
        main_db_manager = "src/infrastructure/database_manager.py"
        if (self.project_root / main_db_manager).exists():
            logger.info(f"✅ Single database manager: {main_db_manager}")
        else:
            logger.warning("⚠️ Main database manager not found")
    
    def _consolidate_event_engines(self, results: Dict[str, Any]):
        """Consolidate duplicate event engines."""
        logger.info("⚡ Consolidating event engines...")
        
        # Event engines should be consolidated
        event_engine_files = [
            "src/infrastructure/adapters/unified_engine.py",
            "src/infrastructure/adapters/clean_unified_engine.py"
        ]
        
        # Keep the clean implementation
        main_file = "src/infrastructure/adapters/unified_engine.py"
        for file_path in event_engine_files:
            if file_path != main_file:
                full_path = self.project_root / file_path
                if full_path.exists():
                    if self._remove_file(file_path, "duplicate_event_engines", results):
                        logger.info(f"✅ Consolidated event engine: kept {main_file}, removed {file_path}")
    
    def _generate_cleanup_report(self, results: Dict[str, Any]):
        """Generate comprehensive cleanup report."""
        logger.info("📊 Generating cleanup report...")
        
        # Calculate summary
        results["summary"] = {
            "files_removed_count": len(results["files_removed"]),
            "directories_cleaned_count": len(results["directories_cleaned"]),
            "backups_created_count": len(results["backups_created"]),
            "errors_count": len(results["errors"]),
            "cleanup_log_entries": len(self.cleanup_log)
        }
        
        # Save detailed report
        report_file = self.project_root / "reports" / f"cleanup_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        report_file.parent.mkdir(exist_ok=True)
        
        with open(report_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        # Save text summary
        summary_file = self.project_root / "reports" / f"cleanup_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(summary_file, 'w') as f:
            f.write(self._generate_text_summary(results))
        
        logger.info(f"📄 Cleanup report saved to {report_file}")
        logger.info(f"📄 Cleanup summary saved to {summary_file}")
    
    def _generate_text_summary(self, results: Dict[str, Any]) -> str:
        """Generate human-readable text summary."""
        summary = results["summary"]
        
        report = f"""
COMPREHENSIVE DUPLICATE CLEANUP REPORT
======================================
Timestamp: {results['timestamp']}

SUMMARY
-------
Files Removed: {summary['files_removed_count']}
Directories Cleaned: {summary['directories_cleaned_count']}
Backups Created: {summary['backups_created_count']}
Errors: {summary['errors_count']}

FILES REMOVED
-------------
{chr(10).join(f"- {file}" for file in results['files_removed'])}

DIRECTORIES CLEANED
-------------------
{chr(10).join(f"- {dir}" for dir in results['directories_cleaned'])}

BACKUPS CREATED
---------------
{chr(10).join(f"- {backup}" for backup in results['backups_created'])}

ERRORS
------
{chr(10).join(f"- {error}" for error in results['errors'])}

CLEANUP LOG
-----------
{chr(10).join(f"- {entry}" for entry in self.cleanup_log)}

NEXT STEPS
----------
1. Verify all essential functionality still works
2. Update imports that may reference removed files
3. Run comprehensive test suite
4. Proceed with SOLID principles compliance (Phase 3)
"""
        
        return report


def main():
    """Main entry point for duplicate cleanup."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Comprehensive Duplicate File Cleanup")
    parser.add_argument("--project-root", type=Path, default=Path.cwd(), help="Project root directory")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be removed without actually removing")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run cleanup
    cleanup = DuplicateCleanup(args.project_root)
    
    if args.dry_run:
        logger.info("🔍 DRY RUN MODE - No files will be removed")
        # TODO: Implement dry run mode
    else:
        results = cleanup.run_comprehensive_cleanup()
        
        # Print summary
        summary = results["summary"]
        print(f"\n✅ Cleanup completed:")
        print(f"   Files removed: {summary['files_removed_count']}")
        print(f"   Directories cleaned: {summary['directories_cleaned_count']}")
        print(f"   Backups created: {summary['backups_created_count']}")
        print(f"   Errors: {summary['errors_count']}")
        
        if summary['errors_count'] > 0:
            print(f"\n❌ Errors encountered:")
            for error in results["errors"]:
                print(f"   - {error}")
        
        # Exit with appropriate code
        sys.exit(0 if summary['errors_count'] == 0 else 1)


if __name__ == "__main__":
    main()