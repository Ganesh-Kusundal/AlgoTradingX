#!/usr/bin/env python3
"""Comprehensive analysis of data file usage across the entire codebase."""

import os
import re
from pathlib import Path
from collections import defaultdict

def comprehensive_analysis():
    """Analyze all possible usage patterns for data files."""

    data_dir = Path("/Users/apple/Downloads/AlgoTrading/data")
    project_root = Path("/Users/apple/Downloads/AlgoTrading")

    # Get all parquet files
    parquet_files = list(data_dir.glob("*_minute.parquet"))
    symbols_in_files = {f.stem.replace('_minute', '') for f in parquet_files}

    print(f"📊 Total Parquet files: {len(parquet_files)}")
    print(f"📊 Symbols in files: {len(symbols_in_files)}")

    # Analysis categories
    used_symbols = set()
    usage_patterns = []

    # 1. Check test files
    test_files = list((project_root / "tests").rglob("*.py"))
    test_symbols = set()

    for test_file in test_files:
        try:
            content = test_file.read_text()
            # Find symbol references in various patterns
            patterns = [
                r"symbols\s*=\s*\[([^\]]+)\]",  # symbols = ["AXISBANK"]
                r"symbols\s*=\s*([\"'][^\"']+[\"'])",  # symbols = "AXISBANK"
                r"symbol\s*=\s*([\"'][^\"']+[\"'])",  # symbol = "AXISBANK"
                r"symbols.*=.*\[.*([A-Z]+)",  # symbols = [..., AXISBANK, ...]
                r"([A-Z]{3,10})\s*[\"']",  # Direct symbol references
            ]

            for pattern in patterns:
                matches = re.findall(pattern, content)
                for match in matches:
                    # Clean up the match
                    symbol = match.strip(' "\'[],')
                    if len(symbol) >= 3 and symbol.isalpha():
                        test_symbols.add(symbol.upper())

        except Exception as e:
            print(f"Error reading {test_file}: {e}")

    print(f"🔍 Symbols in test files: {len(test_symbols)}")
    usage_patterns.append(("Test files", test_symbols))

    # 2. Check conftest.py specifically
    conftest_symbols = set()
    conftest_file = project_root / "tests" / "conftest.py"
    if conftest_file.exists():
        content = conftest_file.read_text()
        # Look for parquet file references
        parquet_refs = re.findall(r"([A-Z]+)_minute\.parquet", content)
        conftest_symbols.update(parquet_refs)

    print(f"🔧 Symbols in conftest.py: {conftest_symbols}")
    usage_patterns.append(("Conftest.py", conftest_symbols))

    # 3. Check for database references
    db_symbols = set()
    db_files = list(project_root.rglob("*.py"))
    for db_file in db_files:
        try:
            content = db_file.read_text()
            # Look for database table references
            db_patterns = [
                r"FROM\s+([A-Z]+)",  # FROM AXISBANK
                r"table\s*=\s*([\"'][^\"']+[\"'])",  # table = "AXISBANK"
                r"([A-Z]+)\s+AS",  # AXISBANK AS
            ]

            for pattern in db_patterns:
                matches = re.findall(pattern, content)
                for match in matches:
                    symbol = match.strip(' "\'')
                    if len(symbol) >= 3 and symbol.isalpha():
                        db_symbols.add(symbol.upper())

        except:
            pass

    print(f"🗄️ Symbols in database queries: {len(db_symbols)}")
    usage_patterns.append(("Database queries", db_symbols))

    # 4. Check for direct file references
    file_refs = set()
    for py_file in project_root.rglob("*.py"):
        try:
            content = py_file.read_text()
            # Look for .parquet file references
            parquet_matches = re.findall(r"([A-Z]+)_minute\.parquet", content)
            file_refs.update(parquet_matches)
        except:
            pass

    print(f"📁 Direct file references: {file_refs}")
    usage_patterns.append(("Direct file refs", file_refs))

    # 5. Check configuration files
    config_symbols = set()
    for config_file in [data_dir / "ind_nifty500list.csv"]:
        if config_file.exists():
            try:
                if config_file.suffix == '.csv':
                    import pandas as pd
                    df = pd.read_csv(config_file)
                    if 'Symbol' in df.columns:
                        config_symbols.update(df['Symbol'].str.upper().tolist())
            except:
                pass

    print(f"⚙️ Symbols in config files: {len(config_symbols)}")
    usage_patterns.append(("Config files", config_symbols))

    # Compile all used symbols
    all_used_symbols = set()
    for category, symbols in usage_patterns:
        all_used_symbols.update(symbols)

    # Add symbols that might be used indirectly
    # (symbols that exist in files but might be referenced dynamically)
    potential_used = set()

    # Check for any dynamic symbol loading patterns
    for py_file in project_root.rglob("*.py"):
        try:
            content = py_file.read_text()
            if any(keyword in content for keyword in ['symbol', 'symbols', 'ticker', 'stock']):
                # This file might dynamically load symbols
                # For now, we'll be conservative and check manually
                pass
        except:
            pass

    print(f"\n🎯 All identified used symbols: {len(all_used_symbols)}")
    for category, symbols in usage_patterns:
        if symbols:
            print(f"  - {category}: {sorted(symbols)}")

    # Analysis
    unused_files = []
    for f in parquet_files:
        symbol = f.stem.replace('_minute', '')
        if symbol not in all_used_symbols:
            unused_files.append(f)

    print("\n🔍 ANALYSIS RESULTS:")
    print(f"Total files: {len(parquet_files)}")
    print(f"Used symbols: {len(all_used_symbols)}")
    print(f"Unused files: {len(unused_files)}")
    print(f"Space savings: ~{len(unused_files) * 30 / 1024:.1f} GB")

    # Show unused symbols
    unused_symbols = {f.stem.replace('_minute', '') for f in unused_files}
    print(f"\n❌ Symbols not referenced anywhere: {len(unused_symbols)}")
    if len(unused_symbols) <= 20:
        print(f"Unused symbols: {sorted(unused_symbols)}")

    return unused_files, all_used_symbols

if __name__ == "__main__":
    unused_files, used_symbols = comprehensive_analysis()
