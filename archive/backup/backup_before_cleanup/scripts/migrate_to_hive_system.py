#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Migration Script to Hive-Based System

This script helps migrate from the old database/parquet file system
to the new Hive-partitioned system with proper cleanup.
"""

import os
import shutil
import logging
from pathlib import Path
from typing import List, Dict, Any
import sys

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HiveMigrationManager:
    """Manages migration from old system to new Hive-based system."""
    
    def __init__(self, project_root: Path = None):
        """Initialize migration manager."""
        self.project_root = project_root or Path.cwd()
        self.backup_dir = self.project_root / "backup_old_system"
        
        # Files and directories to backup/remove
        self.old_database_files = [
            "data/duckdb/ohlcv.db",
            "data/duckdb/parquet_based_ohlcv.db", 
            "data/duckdb/robust_ohlcv.db",
            "data/duckdb/trading_data.db",
            "trading.db"
        ]
        
        self.old_scripts = [
            "analyze_data_usage.py",
            "analyze_duckdb_databases.py", 
            "cleanup_data_files.py",
            "cleanup_duckdb_databases.py",
            "comprehensive_data_analysis.py",
            "create_hive_partitions.py",
            "dashboard_server.py",
            "diagnose_data_loading.py",
            "example_mac_backtest.py",
            "example_unified_engine.py",
            "temp_data_stats.py"
        ]
        
        self.old_modules_to_deprecate = [
            "src/database/legacy_clean_db_manager.py",
            "src/database/legacy_database_manager.py", 
            "src/database/legacy_duckdb_manager.py",
            "src/core/mock_execution_service.py",
            "src/core/mock_portfolio_manager.py",
            "src/core/mock_risk_manager.py",
            "src/core/mock_strategy_manager.py",
            "src/strategies/ma_crossover.py",
            "src/strategies/mean_reversion.py"
        ]
        
    def create_backup(self) -> bool:
        """Create backup of old system components."""
        logger.info("Creating backup of old system components...")
        
        try:
            # Create backup directory
            self.backup_dir.mkdir(exist_ok=True)
            
            # Backup old database files
            db_backup_dir = self.backup_dir / "databases"
            db_backup_dir.mkdir(exist_ok=True)
            
            for db_file in self.old_database_files:
                db_path = self.project_root / db_file
                if db_path.exists():
                    backup_path = db_backup_dir / db_path.name
                    shutil.copy2(db_path, backup_path)
                    logger.info(f"Backed up: {db_file}")
            
            # Backup old scripts  
            script_backup_dir = self.backup_dir / "scripts"
            script_backup_dir.mkdir(exist_ok=True)
            
            for script in self.old_scripts:
                script_path = self.project_root / script
                if script_path.exists():
                    backup_path = script_backup_dir / script_path.name
                    shutil.copy2(script_path, backup_path)
                    logger.info(f"Backed up: {script}")
            
            # Backup deprecated modules
            module_backup_dir = self.backup_dir / "deprecated_modules"
            module_backup_dir.mkdir(exist_ok=True)
            
            for module in self.old_modules_to_deprecate:
                module_path = self.project_root / module
                if module_path.exists():
                    # Preserve directory structure
                    relative_path = module_path.relative_to(self.project_root)
                    backup_path = module_backup_dir / relative_path
                    backup_path.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(module_path, backup_path)
                    logger.info(f"Backed up: {module}")
            
            logger.info(f"✅ Backup completed successfully in: {self.backup_dir}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Backup failed: {e}")
            return False
    
    def clean_old_files(self, confirm: bool = False) -> bool:
        """Clean up old system files (after backup)."""
        if not confirm:
            logger.warning("Cleanup not confirmed. Use confirm=True to proceed.")
            return False
        
        logger.info("Cleaning up old system files...")
        
        try:
            files_removed = 0
            
            # Remove old database files
            for db_file in self.old_database_files:
                db_path = self.project_root / db_file
                if db_path.exists():
                    db_path.unlink()
                    logger.info(f"Removed: {db_file}")
                    files_removed += 1
            
            # Remove old scripts
            for script in self.old_scripts:
                script_path = self.project_root / script
                if script_path.exists():
                    script_path.unlink()
                    logger.info(f"Removed: {script}")
                    files_removed += 1
            
            # Mark deprecated modules (don't delete, just rename)
            for module in self.old_modules_to_deprecate:
                module_path = self.project_root / module
                if module_path.exists():
                    deprecated_path = module_path.with_suffix('.deprecated')
                    module_path.rename(deprecated_path)
                    logger.info(f"Deprecated: {module} -> {deprecated_path.name}")
                    files_removed += 1
            
            logger.info(f"✅ Cleanup completed: {files_removed} files processed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Cleanup failed: {e}")
            return False
    
    def update_imports(self) -> bool:
        """Update import statements in remaining files."""
        logger.info("Updating import statements...")
        
        # Files that need import updates
        files_to_update = [
            "src/core/event_engine.py",
            "src/database/__init__.py"
        ]
        
        import_replacements = {
            'from src.infrastructure.database_manager import': 'from src.infrastructure.database_manager import',
            'from src.infrastructure.database_manager import': 'from src.infrastructure.database_manager import',
            'get_database_manager': 'get_database_manager',
            "read_parquet('data/*_minute.parquet')": "read_parquet('data_hive_5min/**/*.parquet')",
            "read_parquet('data/{symbol}_minute.parquet')": "market_data_service.get_symbol_data('{symbol}')"
        }
        
        try:
            files_updated = 0
            
            for file_path in files_to_update:
                full_path = self.project_root / file_path
                if not full_path.exists():
                    continue
                
                # Read file content
                with open(full_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Apply replacements
                original_content = content
                for old_pattern, new_pattern in import_replacements.items():
                    content = content.replace(old_pattern, new_pattern)
                
                # Write back if changed
                if content != original_content:
                    with open(full_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                    logger.info(f"Updated imports in: {file_path}")
                    files_updated += 1
            
            logger.info(f"✅ Import updates completed: {files_updated} files updated")
            return True
            
        except Exception as e:
            logger.error(f"❌ Import update failed: {e}")
            return False
    
    def create_migration_summary(self) -> Dict[str, Any]:
        """Create a summary of the migration process."""
        
        # Check what exists
        hive_data_exists = (self.project_root / "data_hive_5min").exists()
        backup_exists = self.backup_dir.exists()
        
        # Count old files still present
        old_files_remaining = 0
        for db_file in self.old_database_files:
            if (self.project_root / db_file).exists():
                old_files_remaining += 1
        
        for script in self.old_scripts:
            if (self.project_root / script).exists():
                old_files_remaining += 1
        
        deprecated_files = 0
        for module in self.old_modules_to_deprecate:
            deprecated_path = self.project_root / (module + '.deprecated')
            if deprecated_path.exists():
                deprecated_files += 1
        
        summary = {
            'migration_status': {
                'hive_data_available': hive_data_exists,
                'backup_created': backup_exists,
                'old_files_remaining': old_files_remaining,
                'deprecated_files': deprecated_files
            },
            'next_steps': [],
            'warnings': []
        }
        
        # Generate recommendations
        if not hive_data_exists:
            summary['warnings'].append("Hive data not found - run conversion first")
            summary['next_steps'].append("Run: python3 scripts/run_hive_conversion.py")
        
        if old_files_remaining > 0:
            summary['warnings'].append(f"{old_files_remaining} old files still present")
            summary['next_steps'].append("Consider running cleanup with confirm=True")
        
        if hive_data_exists and old_files_remaining == 0:
            summary['next_steps'].append("Migration complete! Test with: python3 demos/hive_trading_system_demo.py")
        
        return summary
    
    def run_full_migration(self, cleanup: bool = False) -> bool:
        """Run complete migration process."""
        logger.info("Starting full migration to Hive-based system...")
        
        success = True
        
        # Step 1: Create backup
        if not self.create_backup():
            logger.error("Migration aborted - backup failed")
            return False
        
        # Step 2: Update imports
        if not self.update_imports():
            logger.warning("Import updates failed - continuing anyway")
            success = False
        
        # Step 3: Clean up (if requested)
        if cleanup:
            if not self.clean_old_files(confirm=True):
                logger.warning("Cleanup failed - continuing anyway")
                success = False
        
        # Step 4: Generate summary
        summary = self.create_migration_summary()
        
        logger.info("\n" + "="*50)
        logger.info("MIGRATION SUMMARY")
        logger.info("="*50)
        logger.info(f"Hive data available: {summary['migration_status']['hive_data_available']}")
        logger.info(f"Backup created: {summary['migration_status']['backup_created']}")
        logger.info(f"Old files remaining: {summary['migration_status']['old_files_remaining']}")
        logger.info(f"Deprecated files: {summary['migration_status']['deprecated_files']}")
        
        if summary['warnings']:
            logger.warning("WARNINGS:")
            for warning in summary['warnings']:
                logger.warning(f"  - {warning}")
        
        if summary['next_steps']:
            logger.info("NEXT STEPS:")
            for step in summary['next_steps']:
                logger.info(f"  - {step}")
        
        return success


def main():
    """Main migration function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Migrate to Hive-based trading system")
    parser.add_argument('--cleanup', action='store_true', help='Remove old files after backup')
    parser.add_argument('--backup-only', action='store_true', help='Only create backup, no cleanup')
    args = parser.parse_args()
    
    # Initialize migration manager
    migrator = HiveMigrationManager()
    
    try:
        if args.backup_only:
            success = migrator.create_backup()
        else:
            success = migrator.run_full_migration(cleanup=args.cleanup)
        
        if success:
            print("\n✅ Migration process completed successfully!")
            if not args.cleanup and not args.backup_only:
                print("\nTo complete cleanup, run:")
                print("  python3 scripts/migrate_to_hive_system.py --cleanup")
        else:
            print("\n⚠️ Migration completed with warnings - check logs above")
        
        return 0 if success else 1
        
    except Exception as e:
        logger.error(f"Migration failed: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())