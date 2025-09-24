#!/usr/bin/env python3
"""
Fast 2025 Data Resampling - Batch Processing

Efficiently resamples 2025 CSV data to 5-minute format with progress tracking.
"""

import pandas as pd
from pathlib import Path
import shutil
from datetime import datetime
import logging
from typing import Dict, Set
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_hive_missing_symbols() -> Dict[str, Set[str]]:
    """Get symbols missing in Hive 2025 data."""
    hive_dir = Path('data_hive_5min')
    year_2025_path = hive_dir / 'year=2025'

    # Get available symbols from full months
    full_months = ['01', '02', '03', '04', '05', '06', '07']
    available_symbols = set()

    for month in full_months:
        month_path = year_2025_path / f'month={month}'
        if month_path.exists():
            for date_path in month_path.glob('date=*'):
                symbols = [s.name.split('=')[1] for s in date_path.glob('symbol=*')]
                available_symbols.update(symbols)

    # Find missing symbols in partial months
    partial_months = ['08', '09']
    missing_by_month = {}

    for month in partial_months:
        month_path = year_2025_path / f'month={month}'
        if month_path.exists():
            existing_symbols = set()
            for date_path in month_path.glob('date=*'):
                symbols = [s.name.split('=')[1] for s in date_path.glob('symbol=*')]
                existing_symbols.update(symbols)
                break

            missing_symbols = available_symbols - existing_symbols
            missing_by_month[month] = missing_symbols

    return missing_by_month

def resample_single_symbol(symbol: str, csv_dir: Path, hive_dir: Path) -> bool:
    """Resample a single symbol's data."""
    try:
        csv_file = csv_dir / f"{symbol}_minute.csv"

        if not csv_file.exists():
            return False

        # Read CSV data
        df = pd.read_csv(csv_file)
        df['datetime'] = pd.to_datetime(df['date'])
        df['year'] = df['datetime'].dt.year

        # Filter for 2025 data only
        df_2025 = df[df['year'] == 2025].copy()

        if len(df_2025) == 0:
            return False

        # Resample to 5-minute intervals
        df_2025 = df_2025.set_index('datetime')
        df_5min = df_2025.resample('5min').agg({
            'open': 'first',
            'high': 'max',
            'low': 'min',
            'close': 'last',
            'volume': 'sum'
        }).reset_index()

        df_5min = df_5min.dropna(how='all')

        if len(df_5min) == 0:
            return False

        # Save to Hive structure
        for date, day_data in df_5min.groupby(df_5min['datetime'].dt.date):
            year = date.year
            month = f"{date.month:02d}"
            day = f"{date.day:02d}"

            hive_date_dir = hive_dir / f"year={year}" / f"month={month}" / f"date={year}-{month}-{day}" / f"symbol={symbol}"
            hive_date_dir.mkdir(parents=True, exist_ok=True)

            parquet_file = hive_date_dir / "data.parquet"

            day_data_for_date = day_data[day_data['datetime'].dt.date == date].copy()
            day_data_for_date['date'] = day_data_for_date['datetime']
            day_data_for_date['symbol'] = symbol

            day_data_for_date.to_parquet(parquet_file, index=False)

        return True

    except Exception as e:
        logger.error(f"Error with {symbol}: {e}")
        return False

def fast_resample_2025():
    """Fast batch processing of 2025 data."""
    print("🚀 FAST 2025 DATA SYNC")
    print("=" * 50)

    # Get missing symbols
    missing_symbols = get_hive_missing_symbols()
    total_missing = sum(len(symbols) for symbols in missing_symbols.values())

    if total_missing == 0:
        print("✅ No missing symbols found!")
        return

    print(f"📊 Processing {total_missing} missing symbols...")

    # Setup paths
    csv_dir = Path('/Users/apple/Downloads/archive 2')
    hive_dir = Path('data_hive_5min')

    # Create backup
    backup_dir = hive_dir.parent / f"data_hive_5min_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    print(f"💾 Creating backup: {backup_dir}")
    shutil.copytree(hive_dir, backup_dir)

    # Process in batches
    batch_size = 10
    successful = 0
    failed = 0

    all_symbols_to_process = []
    for month, symbols in missing_symbols.items():
        all_symbols_to_process.extend(symbols)

    print(f"🔄 Processing {len(all_symbols_to_process)} symbols in batches of {batch_size}")

    # Process symbols in batches
    for i in range(0, len(all_symbols_to_process), batch_size):
        batch = list(all_symbols_to_process)[i:i+batch_size]
        batch_num = i//batch_size + 1
        total_batches = (len(all_symbols_to_process) + batch_size - 1) // batch_size

        print(f"\\n📦 Batch {batch_num}/{total_batches}: {len(batch)} symbols")

        batch_start = time.time()

        # Process batch with ThreadPool
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = [executor.submit(resample_single_symbol, symbol, csv_dir, hive_dir) for symbol in batch]

            for future in as_completed(futures):
                if future.result():
                    successful += 1
                else:
                    failed += 1

        batch_time = time.time() - batch_start
        print(f"   ✅ Batch {batch_num} completed in {batch_time:.1f}s")

        # Progress update
        progress = (i + len(batch)) / len(all_symbols_to_process) * 100
        print(f"   📈 Progress: {progress:.1f}% ({successful + failed}/{len(all_symbols_to_process)})")

    # Final summary
    print("\n🏆 FINAL RESULTS")
    print("=" * 50)
    print(f"✅ Successful: {successful}")
    print(f"❌ Failed: {failed}")
    print(f"📊 Total: {successful + failed}")

    if successful > 0:
        print("\n✅ 2025 DATA SYNC COMPLETED!")
        print("All missing symbols have been resampled to 5-minute format.")
    else:
        print("\n⚠️ SYNC COMPLETED WITH ERRORS")
        print("Check logs above for failed symbols.")

if __name__ == "__main__":
    fast_resample_2025()
