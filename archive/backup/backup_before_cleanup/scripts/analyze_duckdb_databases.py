#!/usr/bin/env python3
"""Comprehensive DuckDB database analysis and cleanup plan."""

import os
from pathlib import Path
import subprocess

def analyze_databases():
    """Analyze all DuckDB databases in the project."""

    print("🔍 COMPREHENSIVE DUCKDB DATABASE ANALYSIS")
    print("=" * 60)

    # Find all database files
    db_files = []
    for root, dirs, files in os.walk("/Users/apple/Downloads/AlgoTrading"):
        for file in files:
            if file.endswith('.db') or 'duckdb' in file.lower():
                db_files.append(os.path.join(root, file))

    print(f"📊 Found {len(db_files)} database files:")
    print()

    # Analyze each database
    total_size = 0
    db_info = []

    for db_file in db_files:
        try:
            size = os.path.getsize(db_file)
            size_mb = size / (1024 * 1024)
            total_size += size

            # Get database info
            try:
                result = subprocess.run([
                    'duckdb', '-c',
                    f"SELECT COUNT(*) as tables FROM information_schema.tables WHERE table_type = 'BASE TABLE'; .exit"
                ], cwd=os.path.dirname(db_file), capture_output=True, text=True, timeout=10)

                table_count = "Unknown"
                if result.returncode == 0:
                    lines = result.stdout.strip().split('\n')
                    if len(lines) >= 2:
                        table_count = lines[-1].strip()

            except:
                table_count = "N/A"

            db_info.append({
                'path': db_file,
                'size_mb': size_mb,
                'table_count': table_count
            })

            print(f"📁 {db_file}")
            print(f"   Size: {size_mb:.1f} MB")
            print(f"   Tables: {table_count}")
            print()

        except Exception as e:
            print(f"❌ Error analyzing {db_file}: {e}")
            print()

    # Summary
    total_size_gb = total_size / (1024 * 1024 * 1024)
    print("📈 SUMMARY:")
    print(f"   Total databases: {len(db_files)}")
    print(f"   Total size: {total_size_gb:.2f} GB")
    print()

    # Categorize databases
    print("🎯 DATABASE CATEGORIES:")
    print()

    # Main databases
    main_dbs = [db for db in db_info if 'data/duckdb' in db['path'] and db['size_mb'] > 1000]
    if main_dbs:
        print("🏢 MAIN PRODUCTION DATABASES:")
        for db in sorted(main_dbs, key=lambda x: x['size_mb'], reverse=True):
            print(f"   📊 {os.path.basename(db['path'])}: {db['size_mb']:.1f} MB")
        print()

    # Test databases
    test_dbs = [db for db in db_info if 'test' in db['path'].lower() or db['size_mb'] < 100]
    if test_dbs:
        test_total = sum(db['size_mb'] for db in test_dbs)
        print(f"🧪 TEST DATABASES ({len(test_dbs)} files, {test_total:.1f} MB total):")
        for db in test_dbs:
            print(f"   📄 {os.path.basename(db['path'])}: {db['size_mb']:.1f} MB")
        print()

    # Small utility databases
    small_dbs = [db for db in db_info if 100 <= db['size_mb'] <= 1000]
    if small_dbs:
        small_total = sum(db['size_mb'] for db in small_dbs)
        print(f"🔧 UTILITY DATABASES ({len(small_dbs)} files, {small_total:.1f} MB total):")
        for db in small_dbs:
            print(f"   📄 {os.path.basename(db['path'])}: {db['size_mb']:.1f} MB")
        print()

    # Check for unused databases
    print("❓ UNUSED DATABASE ANALYSIS:")
    unused_dbs = []

    # Check which databases are referenced in code
    code_refs = []
    for db in db_info:
        db_name = os.path.basename(db['path'])
        result = subprocess.run([
            'grep', '-r', db_name, '/Users/apple/Downloads/AlgoTrading'
        ], capture_output=True, text=True)

        if not result.stdout.strip():
            unused_dbs.append(db)

    if unused_dbs:
        unused_total = sum(db['size_mb'] for db in unused_dbs)
        print(f"   ❌ {len(unused_dbs)} unused databases ({unused_total:.1f} MB):")
        for db in unused_dbs:
            print(f"      🗑️ {os.path.basename(db['path'])}: {db['size_mb']:.1f} MB")
    else:
        print("   ✅ All databases appear to be referenced in code")

    print()
    print("💡 CLEANUP RECOMMENDATIONS:")
    print()

    if test_dbs:
        test_total = sum(db['size_mb'] for db in test_dbs)
        print(f"1. 🧪 Remove test databases: {test_total:.1f} MB savings")

    if unused_dbs:
        unused_total = sum(db['size_mb'] for db in unused_dbs)
        print(f"2. 🗑️ Remove unused databases: {unused_total:.1f} MB savings")

    print("3. 📊 Keep main databases for production use")

    return db_info

if __name__ == "__main__":
    analyze_databases()
