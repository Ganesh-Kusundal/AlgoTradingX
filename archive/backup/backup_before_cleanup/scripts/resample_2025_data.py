#!/usr/bin/env python3
"""
Resample 2025 CSV Data to 5-minute format and fill Hive gaps

This script identifies missing symbols in 2025 Hive data and resamples
the corresponding CSV data from 1-minute to 5-minute format.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import shutil
from datetime import datetime, timedelta
import logging
from typing import List, Dict, Set, Optional
import os

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_hive_missing_symbols() -> Dict[str, Set[str]]:
    """Get symbols missing in Hive 2025 data for each month."""
    hive_dir = Path('data_hive_5min')
    year_2025_path = hive_dir / 'year=2025'

    if not year_2025_path.exists():
        logger.error("2025 Hive data not found!")
        return {}

    # Get available symbols from full months (Jan-Jul)
    full_months = ['01', '02', '03', '04', '05', '06', '07']
    available_symbols = set()

    for month in full_months:
        month_path = year_2025_path / f'month={month}'
        if month_path.exists():
            for date_path in month_path.glob('date=*'):
                symbols = [s.name.split('=')[1] for s in date_path.glob('symbol=*')]
                available_symbols.update(symbols)

    logger.info(f"Found {len(available_symbols)} symbols with full 2025 coverage")

    # Find missing symbols in partial months (Aug-Sep)
    partial_months = ['08', '09']
    missing_by_month = {}

    for month in partial_months:
        month_path = year_2025_path / f'month={month}'
        if month_path.exists():
            existing_symbols = set()
            for date_path in month_path.glob('date=*'):
                symbols = [s.name.split('=')[1] for s in date_path.glob('symbol=*')]
                existing_symbols.update(symbols)
                break  # Just check first date

            missing_symbols = available_symbols - existing_symbols
            missing_by_month[month] = missing_symbols
            logger.info(f"Month {month}: {len(existing_symbols)} existing, {len(missing_symbols)} missing")

    return missing_by_month

def resample_csv_to_5min(csv_file: Path, output_dir: Path, symbol: str) -> bool:
    """Resample 1-minute CSV data to 5-minute format."""
    try:
        logger.info(f"Resampling {symbol}...")

        # Read CSV data
        df = pd.read_csv(csv_file)

        # Parse datetime
        df['datetime'] = pd.to_datetime(df['date'])
        df['date'] = df['datetime'].dt.date
        df['year'] = df['datetime'].dt.year
        df['month'] = df['datetime'].dt.month
        df['day'] = df['datetime'].dt.day

        # Filter for 2025 data only
        df_2025 = df[df['year'] == 2025].copy()

        if len(df_2025) == 0:
            logger.warning(f"No 2025 data for {symbol}")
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

        # Remove rows with all NaN values (gaps in data)
        df_5min = df_5min.dropna(how='all')

        if len(df_5min) == 0:
            logger.warning(f"No valid 5-minute data for {symbol}")
            return False

        # Group by date for Hive structure
        for date, day_data in df_5min.groupby(df_5min['datetime'].dt.date):
            year = date.year
            month = f"{date.month:02d}"
            day = f"{date.day:02d}"

            # Create Hive directory structure
            hive_date_dir = output_dir / f"year={year}" / f"month={month}" / f"date={year}-{month}-{day}" / f"symbol={symbol}"
            hive_date_dir.mkdir(parents=True, exist_ok=True)

            # Save 5-minute data as parquet
            parquet_file = hive_date_dir / "data.parquet"

            # Select only data for this specific date
            day_data_for_date = day_data[day_data['datetime'].dt.date == date].copy()

            if len(day_data_for_date) > 0:
                # Ensure date column is in the right format for Hive
                day_data_for_date['date'] = day_data_for_date['datetime']
                day_data_for_date['symbol'] = symbol

                # Save as parquet
                day_data_for_date.to_parquet(parquet_file, index=False)
                logger.info(f"  Saved {len(day_data_for_date)} records for {symbol} on {date}")

        return True

    except Exception as e:
        logger.error(f"Error resampling {symbol}: {e}")
        return False

def create_hive_structure_for_missing_data(missing_symbols: Dict[str, Set[str]], csv_dir: Path, hive_dir: Path):
    """Create Hive structure for missing 2025 symbols."""
    year_2025_path = hive_dir / 'year=2025'

    successful_imports = 0
    failed_imports = 0

    for month, symbols in missing_symbols.items():
        logger.info(f"Processing month {month} with {len(symbols)} missing symbols...")

        for symbol in symbols:
            csv_file = csv_dir / f"{symbol}_minute.csv"

            if csv_file.exists():
                if resample_csv_to_5min(csv_file, hive_dir, symbol):
                    successful_imports += 1
                else:
                    failed_imports += 1
            else:
                logger.warning(f"CSV file not found for {symbol}")
                failed_imports += 1

    return successful_imports, failed_imports

def main():
    """Main execution function."""
    print("🚀 2025 DATA GAP FILLING")
    print("=" * 50)

    # 1. Analyze current gaps
    missing_symbols = get_hive_missing_symbols()

    if not missing_symbols:
        print("✅ No gaps found in 2025 data!")
        return

    total_missing = sum(len(symbols) for symbols in missing_symbols.values())
    print(f"📊 Found gaps: {total_missing} symbols missing across {len(missing_symbols)} months")

    # 2. Setup paths
    csv_dir = Path('/Users/apple/Downloads/archive 2')
    hive_dir = Path('data_hive_5min')

    if not csv_dir.exists():
        print(f"❌ CSV directory not found: {csv_dir}")
        return

    if not hive_dir.exists():
        print(f"❌ Hive directory not found: {hive_dir}")
        return

    # 3. Create backup
    backup_dir = hive_dir.parent / f"data_hive_5min_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    print(f"💾 Creating backup at: {backup_dir}")
    shutil.copytree(hive_dir, backup_dir)

    # 4. Fill gaps
    print("🔄 Starting data import...")
    successful, failed = create_hive_structure_for_missing_data(missing_symbols, csv_dir, hive_dir)

    # 5. Summary
    print("\n🏆 IMPORT SUMMARY")
    print("=" * 50)
    print(f"✅ Successful imports: {successful}")
    print(f"❌ Failed imports: {failed}")
    print(f"📊 Total processed: {successful + failed}")

    if successful > 0:
        print("\n✅ GAPS FILLED SUCCESSFULLY!")
        print("The 2025 data gaps have been filled with resampled 5-minute data.")
    else:
        print("\n⚠️ NO GAPS WERE FILLED")
        print("Check the logs above for errors.")

if __name__ == "__main__":
    main()
