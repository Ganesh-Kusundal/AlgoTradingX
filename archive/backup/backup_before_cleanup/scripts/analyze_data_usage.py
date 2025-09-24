#!/usr/bin/env python3
"""Analyze data file usage to identify what can be cleaned up."""

import os
from pathlib import Path
import pandas as pd

def analyze_data_usage():
    """Analyze which data files are actually used in the codebase."""

    data_dir = Path("/Users/apple/Downloads/AlgoTrading/data")

    # Get all parquet files
    parquet_files = list(data_dir.glob("*_minute.parquet"))
    print(f"Total Parquet files: {len(parquet_files)}")

    # Get symbols from filenames
    symbols_in_files = set()
    for f in parquet_files:
        symbol = f.stem.replace('_minute', '')
        symbols_in_files.add(symbol)

    print(f"Symbols in files: {len(symbols_in_files)}")

    # Get symbols referenced in code
    symbols_in_code = set()
    test_files = list(Path("/Users/apple/Downloads/AlgoTrading/tests").rglob("*.py"))

    for test_file in test_files:
        try:
            content = test_file.read_text()
            # Look for symbol references
            for symbol in symbols_in_files:
                if symbol in content:
                    symbols_in_code.add(symbol)
        except:
            pass

    print(f"Symbols referenced in tests: {len(symbols_in_code)}")

    # Check NIFTY 500 list
    nifty_file = data_dir / "ind_nifty500list.csv"
    if nifty_file.exists():
        nifty_df = pd.read_csv(nifty_file)
        nifty_symbols = set(nifty_df['Symbol'].str.upper())
        print(f"Symbols in NIFTY 500: {len(nifty_symbols)}")

        # Find intersection
        used_nifty = symbols_in_code.intersection(nifty_symbols)
        print(f"NIFTY symbols used in code: {len(used_nifty)}")

    # Check for files that might be used in conftest.py
    conftest_symbols = ['AXISBANK']  # From conftest.py

    # Summary
    print("\n" + "="*50)
    print("ANALYSIS SUMMARY:")
    print("="*50)
    print(f"Total files: {len(parquet_files)}")
    print(f"Symbols in files: {len(symbols_in_files)}")
    print(f"Symbols in code: {len(symbols_in_code)}")
    print(f"Conftest symbols: {conftest_symbols}")
    print(f"Unused files: {len(parquet_files) - len(symbols_in_code) - len(conftest_symbols)}")

    # List symbols that can be removed
    unused_symbols = symbols_in_files - symbols_in_code
    unused_symbols = unused_symbols - set(conftest_symbols)

    print(f"\nSymbols that can be removed: {len(unused_symbols)}")
    if len(unused_symbols) <= 10:
        print(f"Unused symbols: {sorted(unused_symbols)}")

    return unused_symbols

if __name__ == "__main__":
    unused = analyze_data_usage()
