#!/usr/bin/env python3
"""
Repartition flat parquet files to Hive-style partitioned structure for DuckDB optimization.
Usage: python scripts/repartition_data.py --symbols AXISBANK --output data/partitioned [--dry-run]
"""

import argparse
import pandas as pd
import pyarrow as pa
import pyarrow.dataset as ds
from pathlib import Path
import logging
import shutil

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def repartition_parquet(input_dir: str, output_dir: str, symbols: list, dry_run: bool = False, overwrite: bool = False):
    """
    Repartition flat parquets for given symbols to Hive partitioned structure.
    
    Args:
        input_dir: Path to data/ with flat parquets (e.g., AXISBANK_minute.parquet).
        output_dir: Output path for partitioned (e.g., data/partitioned).
        symbols: List of symbols to process (e.g., ['AXISBANK']).
        dry_run: If True, validate without writing.
        overwrite: If True, overwrite existing partitions without error.
    
    Preserves schema: timestamp (datetime), open/high/low/close (float), volume (int).
    Adds 'symbol' and 'date' (YYYY-MM-DD) columns for partitioning.
    """
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    if output_path.exists() and overwrite:
        shutil.rmtree(output_path)
        output_path.mkdir(parents=True, exist_ok=True)
    
    for symbol in symbols:
        flat_file = input_path / f'{symbol}_minute.parquet'
        if not flat_file.exists():
            logger.warning(f"Flat file not found: {flat_file}")
            continue
        
        logger.info(f"Processing {symbol} from {flat_file}")
        df = pd.read_parquet(flat_file)
        
        # Add symbol and date columns if not present
        if 'symbol' not in df.columns:
            df['symbol'] = symbol
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['date'] = df['timestamp'].dt.date.astype(str)
        
        # Validate schema (Ch. 8.5 basics)
        required_cols = ['timestamp', 'open', 'high', 'low', 'close', 'volume', 'symbol', 'date']
        if not all(col in df.columns for col in required_cols):
            logger.error(f"Missing columns in {symbol}: {set(required_cols) - set(df.columns)}")
            continue
        
        original_count = len(df)
        logger.info(f"Loaded {original_count} rows for {symbol}")
        
        if dry_run:
            logger.info(f"Dry-run: Would partition {original_count} rows into {df['date'].nunique()} dates")
            # Simulate dataset count
            schema = pa.schema([
                ('timestamp', pa.timestamp('us')),
                ('open', pa.float64()), ('high', pa.float64()), ('low', pa.float64()),
                ('close', pa.float64()), ('volume', pa.int64()),
                ('symbol', pa.string()), ('date', pa.string())
            ])
            partitioning = ds.partitioning(schema, flavor='hive')
            # No write, just log
            continue
        
        # Convert to pyarrow Table
        table = pa.Table.from_pandas(df)
        
        # Write partitioned dataset
        partitioning = ds.partitioning(
            pa.schema([('symbol', pa.string()), ('date', pa.string())]), flavor='hive'
        )
        write_options = {}
        if overwrite:
            write_options['existing_data_behavior'] = 'delete_matching'
        
        ds.write_dataset(table, output_path, format='parquet', partitioning=partitioning, basename_template='part-{i}.parquet', **write_options)
        
        logger.info(f"Written partitioned data for {symbol}: {original_count} rows")
    
    logger.info("Repartitioning complete.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Repartition flat parquets to Hive format.")
    parser.add_argument('--symbols', nargs='+', default=['AXISBANK'], help="Symbols to process (default: AXISBANK)")
    parser.add_argument('--input', default='data', help="Input directory with flat parquets")
    parser.add_argument('--output', default='data/partitioned', help="Output directory for partitioned")
    parser.add_argument('--dry-run', action='store_true', help="Validate without writing")
    parser.add_argument('--overwrite', action='store_true', help="Overwrite existing partitions")
    args = parser.parse_args()
    
    repartition_parquet(args.input, args.output, args.symbols, args.dry_run, args.overwrite)