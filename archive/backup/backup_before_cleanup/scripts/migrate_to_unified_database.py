#!/usr/bin/env python3
"""
Migration script to replace all database imports with unified interface.
Follows checklist principles by eliminating duplicate artifacts.
"""

import os
import re
from pathlib import Path

# Mapping of old imports to new unified interface
IMPORT_REPLACEMENTS = {
    # Old database module imports
    'from src.database.centralized_db import': 'from src.infrastructure.database_manager import',
    'from src.database.hive_db_manager import': 'from src.infrastructure.database_manager import',
    'from src.database.db_manager import': 'from src.infrastructure.database_manager import',
    'from src.database.duckdb_manager import': 'from src.infrastructure.database_manager import',
    'from src.database import': 'from src.infrastructure.database_manager import',
    
    # Old core database imports
    'from src.core.database_manager import': 'from src.infrastructure.database_manager import',
    'from src.core.db_manager import': 'from src.infrastructure.database_manager import',
    
    # Function name mappings
    'CentralizedDBManager': 'get_database_manager',
    'HiveMarketDataAdapter': 'get_database_manager',
    'UnifiedDBManager': 'get_database_manager',
    'get_db_manager': 'get_database_manager',
    'init_hive_db': 'initialize_database',
    'init_db': 'initialize_database',
    'mount_data': '# mount_data no longer needed - data pre-mounted',
    'query_data': 'get_database_manager().execute_custom_query',
}

def migrate_file(file_path: Path) -> bool:
    """Migrate a single file to use unified database interface."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Apply import replacements
        for old_import, new_import in IMPORT_REPLACEMENTS.items():
            if old_import in content:
                content = content.replace(old_import, new_import)
                print(f"  Replaced: {old_import} -> {new_import}")
        
        # Apply function name replacements
        for old_func, new_func in IMPORT_REPLACEMENTS.items():
            if old_func in content and 'import' not in old_func:
                content = content.replace(old_func, new_func)
                print(f"  Replaced: {old_func} -> {new_func}")
        
        # Write back if changed
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        
        return False
        
    except Exception as e:
        print(f"  Error migrating {file_path}: {e}")
        return False

def find_database_imports() -> list:
    """Find all files that import from database modules."""
    files_to_migrate = []
    
    # Search in source directories
    for directory in ['src', 'tests', 'scripts', 'demos']:
        if os.path.exists(directory):
            for py_file in Path(directory).rglob('*.py'):
                try:
                    with open(py_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Check if file imports from database modules
                    if any(old_import in content for old_import in IMPORT_REPLACEMENTS.keys() if 'import' in old_import):
                        files_to_migrate.append(py_file)
                        
                except Exception:
                    continue
    
    return files_to_migrate

def main():
    """Main migration function."""
    print("🔄 Starting database import migration...")
    print("📋 Following checklist principle: Remove duplicate artifacts")
    
    # Find files to migrate
    files_to_migrate = find_database_imports()
    print(f"\n📁 Found {len(files_to_migrate)} files with database imports:")
    
    for file_path in files_to_migrate:
        print(f"  - {file_path}")
    
    if not files_to_migrate:
        print("✅ No files need migration!")
        return
    
    # Auto-migrate (no user input needed for automation)
    print(f"\n🚀 Auto-migrating {len(files_to_migrate)} files...")
    
    # Perform migration
    print("\n🚀 Starting migration...")
    migrated_count = 0
    
    for file_path in files_to_migrate:
        print(f"\n📝 Migrating: {file_path}")
        if migrate_file(file_path):
            migrated_count += 1
            print(f"  ✅ Migrated successfully")
        else:
            print(f"  ⏭️  No changes needed")
    
    print(f"\n🎉 Migration completed!")
    print(f"✅ Successfully migrated {migrated_count}/{len(files_to_migrate)} files")
    
    # Next steps
    print("\n📋 Next steps:")
    print("1. Run tests to ensure everything works")
    print("2. Remove old database modules: rm -rf src/database/")
    print("3. Remove duplicate core managers: rm src/core/database_manager.py src/core/db_manager.py")
    print("4. Update imports in any remaining files manually")

if __name__ == "__main__":
    main()
