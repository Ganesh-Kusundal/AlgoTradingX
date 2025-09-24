#!/usr/bin/env python3
"""Convert current Parquet structure to Hive partitioned structure."""

import duckdb
import pandas as pd
from pathlib import Path
import shutil
import os

def create_hive_partitioning():
    """Convert individual stock files to year/month partitioned structure."""

    print('🏗️ HIVE PARTITIONING CONVERSION')
    print('=' * 40)

    # Create output directory structure
    base_dir = Path('/Users/apple/Downloads/AlgoTrading/data')
    hive_dir = base_dir / 'market_data_hive'
    hive_dir.mkdir(exist_ok=True)

    # Connect to all data
    conn = duckdb.connect(':memory:')

    try:
        # Create view of all data
        conn.execute('CREATE VIEW all_data AS SELECT * FROM read_parquet("data/*_minute.parquet")')

        # Get time range
        result = conn.execute('SELECT MIN(timestamp), MAX(timestamp) FROM all_data').fetchone()
        min_date, max_date = result[0], result[1]

        print(f'Data range: {min_date} to {max_date}')

        # Create year/month partitions
        current_date = pd.to_datetime(min_date).replace(day=1)
        end_date = pd.to_datetime(max_date).replace(day=1) + pd.offsets.MonthEnd(0)

        while current_date <= end_date:
            year = current_date.year
            month = current_date.month

            # Create partition directory
            partition_dir = hive_dir / f'year={year}' / f'month={month:02d}'
            partition_dir.mkdir(parents=True, exist_ok=True)

            # Filter data for this month
            next_month = current_date + pd.offsets.MonthEnd(0) + pd.Timedelta(days=1)

            print(f'Processing {year}-{month:02d}...', end=' ')

            # Create partitioned parquet file
            output_file = partition_dir / 'data.parquet'

            conn.execute(f'''
                COPY (
                    SELECT * FROM all_data
                    WHERE timestamp >= '{current_date}'
                    AND timestamp < '{next_month}'
                ) TO '{output_file}' (FORMAT PARQUET)
            ''')

            file_size = output_file.stat().st_size / (1024*1024)
            print(f'✅ {file_size:.1f} MB')

            current_date = next_month.replace(day=1)

        print(f'\\n🎉 Hive partitioning complete!')
        print(f'Output directory: {hive_dir}')

        # Show structure
        print('\\n📁 New structure:')
        for year_dir in sorted(hive_dir.glob('year=*')):
            year = year_dir.name
            months = len(list(year_dir.glob('month=*')))
            print(f'   {year}/ ({months} months)')

    except Exception as e:
        print(f'❌ Error: {e}')
    finally:
        conn.close()

if __name__ == "__main__":
    create_hive_partitioning()
