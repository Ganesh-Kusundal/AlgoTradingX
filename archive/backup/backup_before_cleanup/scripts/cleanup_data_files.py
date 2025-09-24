#!/usr/bin/env python3
"""Clean up unused data files to reduce disk usage."""

import os
from pathlib import Path
import shutil

def cleanup_data_files():
    """Remove unused Parquet files, keeping only those needed for tests."""

    data_dir = Path("/Users/apple/Downloads/AlgoTrading/data")

    # Symbols that are actually used in tests
    used_symbols = {
        'AXISBANK',    # Main test symbol (conftest.py, multiple tests)
        'HDFC',        # Used in test_query_builder.py
        'ADANIPORTS'   # Used in acceptance tests
    }

    print(f"Keeping symbols: {sorted(used_symbols)}")

    # Get all parquet files
    parquet_files = list(data_dir.glob("*_minute.parquet"))
    print(f"Total Parquet files: {len(parquet_files)}")

    # Categorize files
    to_keep = []
    to_remove = []

    for f in parquet_files:
        symbol = f.stem.replace('_minute', '')
        if symbol in used_symbols:
            to_keep.append(f)
        else:
            to_remove.append(f)

    print(f"Files to keep: {len(to_keep)}")
    print(f"Files to remove: {len(to_remove)}")

    # Show what will be removed (first 10)
    if len(to_remove) <= 10:
        print("Files to remove:")
        for f in to_remove:
            print(f"  - {f.name}")
    else:
        print(f"First 10 files to remove: {to_remove[:10]}")

    # Ask for confirmation
    response = input(f"\nRemove {len(to_remove)} unused files? (y/N): ")
    if response.lower() != 'y':
        print("Cleanup cancelled.")
        return

    # Remove files
    removed_count = 0
    for f in to_remove:
        try:
            f.unlink()
            removed_count += 1
            print(f"Removed: {f.name}")
        except Exception as e:
            print(f"Error removing {f.name}: {e}")

    print(f"\nCleanup complete! Removed {removed_count} files.")

    # Show remaining files
    remaining = list(data_dir.glob("*_minute.parquet"))
    print(f"Remaining files: {len(remaining)}")

    return len(to_remove), removed_count

if __name__ == "__main__":
    cleanup_data_files()
