#!/usr/bin/env python3
"""
Convert minute-level stock data to Hive-partitioned 5-minute timeframe data.

This script:
1. Reads all minute-level parquet files from data/ directory
2. Resamples data to 5-minute timeframes using OHLCV aggregation
3. Partitions data by year/month/date/symbol in Hive format
4. Saves as optimized parquet files with appropriate compression

Directory structure created:
data_hive_5min/year=YYYY/month=MM/date=YYYY-MM-DD/symbol=SYMBOL/data.parquet
"""

import pandas as pd
import numpy as np
from pathlib import Path
import logging
from typing import List, Dict, Optional
import os
import shutil
from datetime import datetime
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import time

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('hive_conversion.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class HivePartitionConverter:
    """Convert minute stock data to Hive-partitioned 5-minute data."""
    
    def __init__(self, 
                 source_dir: str = "data",
                 target_dir: str = "data_hive_5min",
                 compression: str = "snappy",
                 max_workers: Optional[int] = None):
        """
        Initialize the converter.
        
        Args:
            source_dir: Directory containing source minute parquet files
            target_dir: Directory to create Hive partitioned data
            compression: Parquet compression method ('snappy', 'gzip', 'brotli')
            max_workers: Number of parallel workers (None for auto)
        """
        self.source_dir = Path(source_dir)
        self.target_dir = Path(target_dir)
        self.compression = compression
        self.max_workers = max_workers or min(32, (os.cpu_count() or 1) + 4)
        
        # Ensure target directory exists
        self.target_dir.mkdir(exist_ok=True, parents=True)
        
        # Statistics tracking
        self.stats = {
            'files_processed': 0,
            'total_files': 0,
            'records_processed': 0,
            'errors': 0,
            'start_time': None,
            'symbols_processed': set()
        }
    
    def get_source_files(self) -> List[Path]:
        """Get list of all minute parquet files to process."""
        pattern = "*_minute.parquet"
        files = list(self.source_dir.glob(pattern))
        logger.info(f"Found {len(files)} minute parquet files")
        return sorted(files)
    
    def extract_symbol_from_filename(self, filepath: Path) -> str:
        """Extract symbol name from filename."""
        # Remove '_minute.parquet' suffix
        return filepath.stem.replace('_minute', '')
    
    def resample_to_5min(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Resample minute data to 5-minute OHLCV bars.
        
        Args:
            df: DataFrame with minute data
            
        Returns:
            DataFrame with 5-minute resampled data
        """
        # Ensure date is datetime and set as index
        df = df.copy()
        df['date'] = pd.to_datetime(df['date'])
        df.set_index('date', inplace=True)
        
        # Resample to 5-minute bars
        resampled = df.resample('5min').agg({
            'open': 'first',    # First value in the 5-minute window
            'high': 'max',      # Highest value in the window
            'low': 'min',       # Lowest value in the window  
            'close': 'last',    # Last value in the window
            'volume': 'sum'     # Sum of volumes
        }).dropna()  # Remove any NaN rows
        
        # Reset index to get date as column again
        resampled.reset_index(inplace=True)
        
        return resampled
    
    def create_partition_path(self, date: datetime, symbol: str) -> Path:
        """Create Hive partition path for given date and symbol."""
        year = date.strftime('%Y')
        month = date.strftime('%m')
        date_str = date.strftime('%Y-%m-%d')
        
        return self.target_dir / f"year={year}" / f"month={month}" / f"date={date_str}" / f"symbol={symbol}"
    
    def process_single_file(self, filepath: Path) -> Dict:
        """
        Process a single minute parquet file.
        
        Args:
            filepath: Path to the minute parquet file
            
        Returns:
            Dictionary with processing results
        """
        symbol = self.extract_symbol_from_filename(filepath)
        result = {
            'symbol': symbol,
            'filepath': filepath,
            'success': False,
            'records_input': 0,
            'records_output': 0,
            'partitions_created': 0,
            'error': None
        }
        
        try:
            logger.info(f"Processing {symbol} from {filepath}")
            
            # Read the minute data
            df = pd.read_parquet(filepath)
            result['records_input'] = len(df)
            
            # Handle different date column names
            if 'timestamp' in df.columns and 'date' not in df.columns:
                df.rename(columns={'timestamp': 'date'}, inplace=True)
            
            # Validate required columns
            required_cols = ['date', 'open', 'high', 'low', 'close', 'volume']
            if not all(col in df.columns for col in required_cols):
                raise ValueError(f"Missing required columns. Found: {df.columns.tolist()}, Required: {required_cols}")
            
            # Resample to 5-minute data
            df_5min = self.resample_to_5min(df)
            result['records_output'] = len(df_5min)
            
            if len(df_5min) == 0:
                logger.warning(f"No data after resampling for {symbol}")
                return result
            
            # Add symbol column
            df_5min['symbol'] = symbol
            
            # Group by date and save to partitions
            df_5min['date_only'] = pd.to_datetime(df_5min['date']).dt.date
            
            partitions_created = 0
            for date_only, group in df_5min.groupby('date_only'):
                # Convert date_only back to datetime for path creation
                date_dt = datetime.combine(date_only, datetime.min.time())
                partition_path = self.create_partition_path(date_dt, symbol)
                
                # Create directory structure
                partition_path.mkdir(parents=True, exist_ok=True)
                
                # Prepare data for saving (remove the temporary date_only column)
                partition_data = group.drop(['date_only'], axis=1)
                
                # Save partition
                parquet_file = partition_path / "data.parquet"
                partition_data.to_parquet(
                    parquet_file,
                    compression=self.compression,
                    index=False
                )
                partitions_created += 1
            
            result['partitions_created'] = partitions_created
            result['success'] = True
            logger.info(f"Successfully processed {symbol}: {result['records_input']:,} -> {result['records_output']:,} records, {partitions_created} partitions")
            
        except Exception as e:
            result['error'] = str(e)
            logger.error(f"Error processing {symbol}: {e}")
        
        return result
    
    def process_all_files(self, limit_files: Optional[int] = None) -> None:
        """
        Process all minute parquet files with parallel processing.
        
        Args:
            limit_files: Optional limit on number of files to process (for testing)
        """
        source_files = self.get_source_files()
        
        if limit_files:
            source_files = source_files[:limit_files]
            logger.info(f"Processing limited to {limit_files} files")
        
        self.stats['total_files'] = len(source_files)
        self.stats['start_time'] = time.time()
        
        logger.info(f"Starting conversion with {self.max_workers} workers")
        logger.info(f"Source: {self.source_dir}")
        logger.info(f"Target: {self.target_dir}")
        logger.info(f"Compression: {self.compression}")
        
        # Process files in parallel
        with ProcessPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all jobs
            future_to_file = {executor.submit(self.process_single_file, filepath): filepath 
                            for filepath in source_files}
            
            # Collect results
            for future in as_completed(future_to_file):
                filepath = future_to_file[future]
                try:
                    result = future.result()
                    self.stats['files_processed'] += 1
                    
                    if result['success']:
                        self.stats['records_processed'] += result['records_output']
                        self.stats['symbols_processed'].add(result['symbol'])
                    else:
                        self.stats['errors'] += 1
                        logger.error(f"Failed to process {filepath}: {result.get('error', 'Unknown error')}")
                    
                    # Progress update
                    if self.stats['files_processed'] % 10 == 0:
                        elapsed = time.time() - self.stats['start_time']
                        rate = self.stats['files_processed'] / elapsed
                        eta = (self.stats['total_files'] - self.stats['files_processed']) / rate if rate > 0 else 0
                        logger.info(f"Progress: {self.stats['files_processed']}/{self.stats['total_files']} files "
                                  f"({self.stats['files_processed']/self.stats['total_files']*100:.1f}%) "
                                  f"ETA: {eta/60:.1f} minutes")
                
                except Exception as e:
                    self.stats['errors'] += 1
                    logger.error(f"Exception processing {filepath}: {e}")
    
    def generate_summary_report(self) -> str:
        """Generate summary report of the conversion process."""
        elapsed = time.time() - self.stats['start_time'] if self.stats['start_time'] else 0
        
        # Calculate success rate safely
        success_rate = 0.0
        if self.stats['files_processed'] > 0:
            success_rate = ((self.stats['files_processed'] - self.stats['errors']) / self.stats['files_processed'] * 100)
        
        # Calculate performance metrics safely
        files_per_minute = 0.0
        records_per_second = 0.0
        if elapsed > 0:
            files_per_minute = self.stats['files_processed'] / elapsed * 60
            records_per_second = self.stats['records_processed'] / elapsed
        
        report = f"""
=== HIVE PARTITION CONVERSION SUMMARY ===

Processing Statistics:
- Files processed: {self.stats['files_processed']}/{self.stats['total_files']}
- Symbols processed: {len(self.stats['symbols_processed'])}
- Records processed: {self.stats['records_processed']:,}
- Errors: {self.stats['errors']}
- Success rate: {success_rate:.1f}%

Performance:
- Total time: {elapsed/60:.1f} minutes
- Average rate: {files_per_minute:.1f} files/minute
- Records/second: {records_per_second:.0f}

Output:
- Target directory: {self.target_dir}
- Compression: {self.compression}
- Resampling: 1-minute -> 5-minute
- Partitioning: year/month/date/symbol

Directory Structure:
{self.target_dir}/year=YYYY/month=MM/date=YYYY-MM-DD/symbol=SYMBOL/data.parquet
"""
        return report
    
    def analyze_output_structure(self) -> Dict:
        """Analyze the created Hive partition structure."""
        if not self.target_dir.exists():
            return {'error': 'Target directory does not exist'}
        
        analysis = {
            'years': set(),
            'months': set(), 
            'dates': set(),
            'symbols': set(),
            'total_partitions': 0,
            'total_size_mb': 0
        }
        
        # Walk through the directory structure
        for year_dir in self.target_dir.glob('year=*'):
            year = year_dir.name.split('=')[1]
            analysis['years'].add(year)
            
            for month_dir in year_dir.glob('month=*'):
                month = month_dir.name.split('=')[1]
                analysis['months'].add(f"{year}-{month}")
                
                for date_dir in month_dir.glob('date=*'):
                    date = date_dir.name.split('=')[1]
                    analysis['dates'].add(date)
                    
                    for symbol_dir in date_dir.glob('symbol=*'):
                        symbol = symbol_dir.name.split('=')[1]
                        analysis['symbols'].add(symbol)
                        
                        # Count partitions and size
                        data_file = symbol_dir / 'data.parquet'
                        if data_file.exists():
                            analysis['total_partitions'] += 1
                            analysis['total_size_mb'] += data_file.stat().st_size / (1024 * 1024)
        
        # Convert sets to sorted lists for better readability
        analysis['years'] = sorted(list(analysis['years']))
        analysis['months'] = sorted(list(analysis['months']))
        analysis['symbols'] = sorted(list(analysis['symbols']))
        
        return analysis


def main():
    """Main function to run the conversion."""
    parser = argparse.ArgumentParser(description="Convert minute stock data to Hive-partitioned 5-minute data")
    parser.add_argument('--source-dir', default='data', help='Source directory with minute parquet files')
    parser.add_argument('--target-dir', default='data_hive_5min', help='Target directory for Hive partitions')
    parser.add_argument('--compression', default='snappy', choices=['snappy', 'gzip', 'brotli'], help='Parquet compression')
    parser.add_argument('--max-workers', type=int, help='Maximum number of parallel workers')
    parser.add_argument('--limit-files', type=int, help='Limit number of files to process (for testing)')
    parser.add_argument('--clean', action='store_true', help='Clean target directory before conversion')
    parser.add_argument('--analyze-only', action='store_true', help='Only analyze existing output structure')
    
    args = parser.parse_args()
    
    # Initialize converter
    converter = HivePartitionConverter(
        source_dir=args.source_dir,
        target_dir=args.target_dir,
        compression=args.compression,
        max_workers=args.max_workers
    )
    
    if args.analyze_only:
        logger.info("Analyzing existing output structure...")
        analysis = converter.analyze_output_structure()
        
        print("\n=== OUTPUT STRUCTURE ANALYSIS ===")
        print(f"Years: {analysis['years']}")
        print(f"Unique symbols: {len(analysis['symbols'])}")
        print(f"Date range: {min(analysis['dates']) if analysis['dates'] else 'N/A'} to {max(analysis['dates']) if analysis['dates'] else 'N/A'}")
        print(f"Total partitions: {analysis['total_partitions']:,}")
        print(f"Total size: {analysis['total_size_mb']:.1f} MB")
        return
    
    if args.clean and converter.target_dir.exists():
        logger.info(f"Cleaning target directory: {converter.target_dir}")
        shutil.rmtree(converter.target_dir)
        converter.target_dir.mkdir(exist_ok=True, parents=True)
    
    # Run conversion
    try:
        converter.process_all_files(limit_files=args.limit_files)
        
        # Generate and display summary
        summary = converter.generate_summary_report()
        logger.info(summary)
        print(summary)
        
        # Analyze output structure
        analysis = converter.analyze_output_structure()
        print(f"\n=== OUTPUT ANALYSIS ===")
        print(f"Years created: {analysis['years']}")
        print(f"Symbols: {len(analysis['symbols'])}")
        print(f"Total partitions: {analysis['total_partitions']:,}")
        print(f"Total size: {analysis['total_size_mb']:.1f} MB")
        
        # Save detailed analysis
        with open('hive_conversion_analysis.txt', 'w') as f:
            f.write(summary)
            f.write(f"\n\nDetailed Analysis:\n{analysis}")
        
        logger.info("Conversion completed successfully!")
        
    except KeyboardInterrupt:
        logger.info("Conversion interrupted by user")
    except Exception as e:
        logger.error(f"Conversion failed: {e}")
        raise


if __name__ == "__main__":
    main()