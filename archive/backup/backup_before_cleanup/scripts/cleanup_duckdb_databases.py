#!/usr/bin/env python3
"""Simple DuckDB database cleanup analysis."""

import os
from pathlib import Path

def analyze_duckdb_usage():
    """Analyze which DuckDB databases are actually used."""

    data_dir = Path("/Users/apple/Downloads/AlgoTrading/data/duckdb")
    project_root = Path("/Users/apple/Downloads/AlgoTrading")

    print("🔍 DUCKDB DATABASE ANALYSIS")
    print("=" * 50)

    # Get all database files in data/duckdb
    db_files = list(data_dir.glob("*.db"))
    print(f"📊 Found {len(db_files)} DuckDB files in data/duckdb/:")

    total_size = 0
    for db_file in sorted(db_files, key=lambda x: x.stat().st_size, reverse=True):
        size_mb = db_file.stat().st_size / (1024 * 1024)
        total_size += size_mb
        print(f"   📁 {db_file.name}: {size_mb:.1f} MB")

    print(f"\n Total size: {total_size:.1f} MB ({total_size/1024:.1f} GB)")

    # Check which databases are referenced in code
    print("\n DATABASE USAGE ANALYSIS:")    used_dbs = set()
    unused_dbs = []

    for db_file in db_files:
        db_name = db_file.name

        # Check if database is referenced in Python files
        result = os.popen(f"grep -r '{db_name}' /Users/apple/Downloads/AlgoTrading/ | grep -v '.git' | head -1").read()

        if result.strip():
            used_dbs.add(db_name)
            print(f"   ✅ {db_name}: Used in codebase")
        else:
            unused_dbs.append(db_file)
            print(f"   ❌ {db_name}: Not referenced")

    print(f"\n📊 Summary:")
    print(f"   Used databases: {len(used_dbs)}")
    print(f"   Unused databases: {len(unused_dbs)}")

    if unused_dbs:
        unused_size = sum(db.stat().st_size for db in unused_dbs) / (1024 * 1024)
        print(f"   Potential savings: {unused_size:.1f} MB")

        print("\n🗑️ UNUSED DATABASES TO REMOVE:")
        for db in unused_dbs:
            size_mb = db.stat().st_size / (1024 * 1024)
            print(f"   rm {db}  # {size_mb:.1f} MB")

    print("\n💡 RECOMMENDATIONS:")
    print("1. 🗑️ Remove unused databases to save space")
    print("2. 📊 Keep main databases (ohlcv.db, ohlcv_full.db, etc.)")
    print("3. 🔄 Consider consolidating databases if possible")

    return unused_dbs

if __name__ == "__main__":
    unused_dbs = analyze_duckdb_usage()

    if unused_dbs:
        print("
⚠️  BEFORE DELETING - MANUAL VERIFICATION:"        print("   - Check if databases are used in scripts or configs")
        print("   - Verify no important data will be lost")
        print("   - Consider backing up before deletion")

        response = input("
Remove unused databases? (y/N): ")
        if response.lower() == 'y':
            for db in unused_dbs:
                try:
                    db.unlink()
                    print(f"✅ Removed {db.name}")
                except Exception as e:
                    print(f"❌ Error removing {db.name}: {e}")
            print("🧹 Cleanup complete!")
        else:
            print("❌ Cleanup cancelled")
    else:
        print("✅ No unused databases found - all are referenced in code")
