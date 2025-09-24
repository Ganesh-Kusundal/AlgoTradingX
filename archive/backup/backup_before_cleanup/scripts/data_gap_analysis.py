#!/usr/bin/env python3
"""
Data Gap Analysis: Hive vs CSV Archive

Compares data_hive_5min with CSV data at archive 2 directory.
Analyzes gaps, symbol counts per month, and data completeness.
"""

import pandas as pd
import os
import glob
from pathlib import Path
from datetime import datetime, timedelta
import sys
from typing import Dict, List, Set, Tuple

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

def get_hive_symbols_and_dates() -> Tuple[Set[str], Dict[str, Dict[str, int]]]:
    """Get symbols and date structure from Hive data."""
    hive_dir = Path('data_hive_5min')
    symbols = set()
    monthly_counts = {}

    if not hive_dir.exists():
        print("❌ Hive data directory not found!")
        return set(), {}

    # Walk through Hive structure
    for year_path in sorted(hive_dir.glob('year=*')):
        year = year_path.name.split('=')[1]

        for month_path in sorted(year_path.glob('month=*')):
            month = month_path.name.split('=')[1]

            for date_path in sorted(month_path.glob('date=*')):
                date = date_path.name.split('=')[1]
                month_key = f"{year}-{month}"

                if month_key not in monthly_counts:
                    monthly_counts[month_key] = {'symbols': set(), 'dates': 0}

                # Count symbols for this date
                symbol_count = len(list(date_path.glob('symbol=*')))
                monthly_counts[month_key]['symbols'].update([s.name.split('=')[1] for s in date_path.glob('symbol=*')])
                monthly_counts[month_key]['dates'] += 1

                symbols.update([s.name.split('=')[1] for s in date_path.glob('symbol=*')])

    # Convert sets to counts
    for month in monthly_counts:
        monthly_counts[month]['symbol_count'] = len(monthly_counts[month]['symbols'])
        del monthly_counts[month]['symbols']

    return symbols, monthly_counts

def get_csv_symbols_and_dates() -> Tuple[Set[str], Dict[str, Dict[str, int]]]:
    """Get symbols and date ranges from CSV files."""
    csv_dir = Path('/Users/apple/Downloads/archive 2')
    symbols = set()
    monthly_counts = {}

    if not csv_dir.exists():
        print("❌ CSV archive directory not found!")
        return set(), {}

    # Analyze each CSV file
    for csv_file in csv_dir.glob('*_minute.csv'):
        symbol = csv_file.stem.replace('_minute', '')

        try:
            # Read CSV to get date range
            df = pd.read_csv(csv_file, nrows=1000)  # Sample to get structure
            if 'timestamp' in df.columns:
                df['date'] = pd.to_datetime(df['timestamp']).dt.date
            elif 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date']).dt.date
            else:
                print(f"⚠️ No date column in {symbol}")
                continue

            min_date = df['date'].min()
            max_date = df['date'].max()

            # Group by month
            df['year_month'] = df['date'].astype(str).str[:7]

            for month in df['year_month'].unique():
                if month not in monthly_counts:
                    monthly_counts[month] = {'symbols': set(), 'dates': 0}

                monthly_counts[month]['symbols'].add(symbol)
                monthly_counts[month]['dates'] += len(df[df['year_month'] == month]['date'].unique())

            symbols.add(symbol)

        except Exception as e:
            print(f"❌ Error reading {symbol}: {e}")
            continue

    # Convert sets to counts
    for month in monthly_counts:
        monthly_counts[month]['symbol_count'] = len(monthly_counts[month]['symbols'])
        del monthly_counts[month]['symbols']

    return symbols, monthly_counts

def analyze_data_gaps():
    """Analyze gaps between Hive and CSV data."""
    print("🔍 DATA GAP ANALYSIS: HIVE vs CSV")
    print("=" * 60)

    # Get data from both sources
    hive_symbols, hive_monthly = get_hive_symbols_and_dates()
    csv_symbols, csv_monthly = get_csv_symbols_and_dates()

    print(f"📊 Total Symbols:")
    print(f"   CSV Archive: {len(csv_symbols)","}")
    print(f"   Hive System: {len(hive_symbols)","}")

    # Find symbol differences
    only_in_csv = csv_symbols - hive_symbols
    only_in_hive = hive_symbols - csv_symbols
    common_symbols = csv_symbols & hive_symbols

    print(f"\n🔍 Symbol Analysis:")
    print(f"   Common symbols: {len(common_symbols)","}")
    print(f"   Only in CSV: {len(only_in_csv)","}")
    print(f"   Only in Hive: {len(only_in_hive)","}")

    if only_in_csv:
        print(f"   CSV-only symbols: {list(only_in_csv)[:10]}...")

    if only_in_hive:
        print(f"   Hive-only symbols: {list(only_in_hive)[:10]}...")

    # Monthly comparison
    print("
📅 MONTHLY DATA ANALYSIS"    print("-" * 60)

    all_months = sorted(set(csv_monthly.keys()) | set(hive_monthly.keys()))

    print(f"{'Month'"<10"} {'CSV Symbols'"<12"} {'Hive Symbols'"<12"} {'CSV Dates'"<10"} {'Hive Dates'"<10"} {'Status'"<10"}")
    print("-" * 70)

    for month in all_months:
        csv_data = csv_monthly.get(month, {'symbol_count': 0, 'dates': 0})
        hive_data = hive_monthly.get(month, {'symbol_count': 0, 'dates': 0})

        status = "✅" if csv_data['symbol_count'] == hive_data['symbol_count'] else "⚠️"
        if csv_data['symbol_count'] == 0:
            status = "❌"
        elif hive_data['symbol_count'] == 0:
            status = "➕"

        print(f"{month"<10"} {csv_data['symbol_count']"<12"} {hive_data['symbol_count']"<12"} {csv_data['dates']"<10"} {hive_data['dates']"<10"} {status"<10"}")

    # Gap analysis
    print("
🔍 DATA GAPS IDENTIFIED"    print("-" * 60)

    csv_months = set(csv_monthly.keys())
    hive_months = set(hive_monthly.keys())

    missing_in_hive = csv_months - hive_months
    missing_in_csv = hive_months - csv_months

    if missing_in_hive:
        print(f"❌ Missing in Hive ({len(missing_in_hive)} months):")
        for month in sorted(missing_in_hive):
            print(f"   {month}: {csv_monthly[month]['symbol_count']} symbols")

    if missing_in_csv:
        print(f"➕ Missing in CSV ({len(missing_in_csv)} months):")
        for month in sorted(missing_in_csv):
            print(f"   {month}: {hive_monthly[month]['symbol_count']} symbols")

    # Summary statistics
    print("
📈 SUMMARY STATISTICS"    print("-" * 60)

    total_csv_symbols = sum(m['symbol_count'] for m in csv_monthly.values())
    total_hive_symbols = sum(m['symbol_count'] for m in hive_monthly.values())
    total_csv_dates = sum(m['dates'] for m in csv_monthly.values())
    total_hive_dates = sum(m['dates'] for m in hive_monthly.values())

    print(f"   Total symbol-months in CSV: {total_csv_symbols","}")
    print(f"   Total symbol-months in Hive: {total_hive_symbols","}")
    print(f"   Total trading days in CSV: {total_csv_dates","}")
    print(f"   Total trading days in Hive: {total_hive_dates","}")

    coverage_pct = (len(common_symbols) / len(csv_symbols)) * 100 if csv_symbols else 0
    print(f"   Symbol coverage: {coverage_pct".1f"}%")

    # Recommendations
    print("
🎯 RECOMMENDATIONS"    print("-" * 60)

    if coverage_pct >= 95:
        print("✅ Excellent coverage - systems are well synchronized")
    elif coverage_pct >= 80:
        print("⚠️ Good coverage - minor gaps exist")
    else:
        print("❌ Poor coverage - significant gaps found")

    if missing_in_hive:
        print(f"📥 Need to import {len(missing_in_hive)} months from CSV to Hive")

    if missing_in_csv:
        print(f"📤 Hive has {len(missing_in_csv)} months not in CSV")

    return {
        'csv_symbols': len(csv_symbols),
        'hive_symbols': len(hive_symbols),
        'common_symbols': len(common_symbols),
        'coverage_pct': coverage_pct,
        'missing_in_hive': len(missing_in_hive),
        'missing_in_csv': len(missing_in_csv)
    }

def main():
    """Run the complete data gap analysis."""
    try:
        results = analyze_data_gaps()

        print("
🏆 FINAL RESULTS"        print("=" * 60)
        print(f"   Symbol Coverage: {results['coverage_pct']".1f"}%")
        print(f"   Common Symbols: {results['common_symbols']","}")
        print(f"   Gaps to Address: {results['missing_in_hive'] + results['missing_in_csv']} months")

        if results['coverage_pct'] >= 95:
            print("   ✅ READY FOR PRODUCTION!")
        else:
            print("   ⚠️ NEEDS DATA SYNCHRONIZATION")

    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()




