#!/usr/bin/env python3
"""
Analyze and query Hive-partitioned stock data.
This script provides utilities to explore and validate the converted Hive data.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import logging
import sys
import argparse
from datetime import datetime, timedelta
import os

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class HiveDataAnalyzer:
    """Analyzer for Hive-partitioned stock data."""
    
    def __init__(self, hive_dir: str = "../data_hive_5min"):
        """
        Initialize analyzer.
        
        Args:
            hive_dir: Directory containing Hive-partitioned data
        """
        self.hive_dir = Path(hive_dir)
        if not self.hive_dir.exists():
            raise ValueError(f"Hive directory does not exist: {hive_dir}")
        
        self.structure = self._analyze_structure()
        logger.info(f"Initialized analyzer for {len(self.structure['symbols'])} symbols")
    
    def _analyze_structure(self) -> dict:
        """Analyze the Hive directory structure."""
        structure = {
            'years': set(),
            'months': set(),
            'dates': set(), 
            'symbols': set(),
            'partitions': [],
            'total_size_mb': 0
        }
        
        for year_dir in self.hive_dir.glob('year=*'):
            year = year_dir.name.split('=')[1]
            structure['years'].add(year)
            
            for month_dir in year_dir.glob('month=*'):
                month = month_dir.name.split('=')[1] 
                structure['months'].add(f"{year}-{month}")
                
                for date_dir in month_dir.glob('date=*'):
                    date = date_dir.name.split('=')[1]
                    structure['dates'].add(date)
                    
                    for symbol_dir in date_dir.glob('symbol=*'):
                        symbol = symbol_dir.name.split('=')[1]
                        structure['symbols'].add(symbol)
                        
                        data_file = symbol_dir / 'data.parquet'
                        if data_file.exists():
                            size_mb = data_file.stat().st_size / (1024 * 1024)
                            structure['total_size_mb'] += size_mb
                            structure['partitions'].append({
                                'year': year,
                                'month': month,
                                'date': date,
                                'symbol': symbol,
                                'file': data_file,
                                'size_mb': size_mb
                            })
        
        # Convert sets to sorted lists
        structure['years'] = sorted(list(structure['years']))
        structure['months'] = sorted(list(structure['months']))
        structure['dates'] = sorted(list(structure['dates']))
        structure['symbols'] = sorted(list(structure['symbols']))
        
        return structure
    
    def print_summary(self):
        """Print summary of the Hive data structure."""
        print("\n" + "="*60)
        print("HIVE DATA STRUCTURE SUMMARY")
        print("="*60)
        print(f"Base directory: {self.hive_dir}")
        print(f"Total partitions: {len(self.structure['partitions']):,}")
        print(f"Total size: {self.structure['total_size_mb']:.1f} MB")
        print(f"Average partition size: {self.structure['total_size_mb']/len(self.structure['partitions']):.3f} MB")
        print()
        
        print(f"Time coverage:")
        print(f"  Years: {self.structure['years']}")
        print(f"  Date range: {min(self.structure['dates'])} to {max(self.structure['dates'])}")
        print()
        
        print(f"Symbol coverage:")
        print(f"  Total symbols: {len(self.structure['symbols'])}")
        print(f"  Sample symbols: {', '.join(self.structure['symbols'][:10])}")
        if len(self.structure['symbols']) > 10:
            print(f"  ... and {len(self.structure['symbols'])-10} more")
        print("="*60)
    
    def get_symbol_data(self, symbol: str, 
                       start_date: str = None, 
                       end_date: str = None) -> pd.DataFrame:
        """
        Get data for a specific symbol.
        
        Args:
            symbol: Stock symbol
            start_date: Start date (YYYY-MM-DD format)
            end_date: End date (YYYY-MM-DD format)
            
        Returns:
            DataFrame with symbol data
        """
        if symbol not in self.structure['symbols']:
            raise ValueError(f"Symbol {symbol} not found. Available: {self.structure['symbols'][:10]}...")
        
        # Find relevant partitions
        partitions = [p for p in self.structure['partitions'] if p['symbol'] == symbol]
        
        # Filter by date range if specified
        if start_date or end_date:
            filtered_partitions = []
            for p in partitions:
                if start_date and p['date'] < start_date:
                    continue
                if end_date and p['date'] > end_date:
                    continue
                filtered_partitions.append(p)
            partitions = filtered_partitions
        
        if not partitions:
            logger.warning(f"No partitions found for {symbol} in specified date range")
            return pd.DataFrame()
        
        # Read and combine partitions
        dfs = []
        for partition in partitions:
            try:
                df = pd.read_parquet(partition['file'])
                dfs.append(df)
            except Exception as e:
                logger.warning(f"Could not read partition {partition['file']}: {e}")
        
        if not dfs:
            return pd.DataFrame()
        
        # Combine and sort
        result = pd.concat(dfs, ignore_index=True)
        result['date'] = pd.to_datetime(result['date'])
        result = result.sort_values('date').reset_index(drop=True)
        
        logger.info(f"Loaded {len(result):,} records for {symbol}")
        return result
    
    def get_date_data(self, date: str) -> pd.DataFrame:
        """
        Get data for all symbols on a specific date.
        
        Args:
            date: Date in YYYY-MM-DD format
            
        Returns:
            DataFrame with all symbols for that date
        """
        if date not in self.structure['dates']:
            raise ValueError(f"Date {date} not found. Available range: {min(self.structure['dates'])} to {max(self.structure['dates'])}")
        
        # Find partitions for this date
        partitions = [p for p in self.structure['partitions'] if p['date'] == date]
        
        if not partitions:
            logger.warning(f"No partitions found for date {date}")
            return pd.DataFrame()
        
        # Read all partitions for this date
        dfs = []
        for partition in partitions:
            try:
                df = pd.read_parquet(partition['file'])
                dfs.append(df)
            except Exception as e:
                logger.warning(f"Could not read partition {partition['file']}: {e}")
        
        if not dfs:
            return pd.DataFrame()
        
        result = pd.concat(dfs, ignore_index=True)
        result['date'] = pd.to_datetime(result['date'])
        result = result.sort_values(['symbol', 'date']).reset_index(drop=True)
        
        logger.info(f"Loaded {len(result):,} records for {len(partitions)} symbols on {date}")
        return result
    
    def validate_data_quality(self, sample_symbols: int = 10) -> dict:
        """
        Validate data quality across a sample of symbols.
        
        Args:
            sample_symbols: Number of symbols to sample for validation
            
        Returns:
            Dictionary with validation results
        """
        logger.info("Starting data quality validation...")
        
        # Sample symbols
        symbols_to_check = self.structure['symbols'][:sample_symbols]
        
        validation = {
            'symbols_checked': len(symbols_to_check),
            'total_records': 0,
            'issues': [],
            'symbol_stats': {}
        }
        
        for symbol in symbols_to_check:
            try:
                df = self.get_symbol_data(symbol)
                if df.empty:
                    validation['issues'].append(f"{symbol}: No data found")
                    continue
                
                validation['total_records'] += len(df)
                
                # Check for issues
                issues = []
                
                # Check for missing values
                missing = df.isnull().sum().sum()
                if missing > 0:
                    issues.append(f"Missing values: {missing}")
                
                # Check OHLC consistency
                invalid_high = (df['high'] < df[['open', 'close']].max(axis=1)).sum()
                invalid_low = (df['low'] > df[['open', 'close']].min(axis=1)).sum()
                if invalid_high > 0:
                    issues.append(f"Invalid highs: {invalid_high}")
                if invalid_low > 0:
                    issues.append(f"Invalid lows: {invalid_low}")
                
                # Check for non-positive prices
                non_positive = (df[['open', 'high', 'low', 'close']] <= 0).any(axis=1).sum()
                if non_positive > 0:
                    issues.append(f"Non-positive prices: {non_positive}")
                
                # Check for negative volumes
                negative_volume = (df['volume'] < 0).sum()
                if negative_volume > 0:
                    issues.append(f"Negative volumes: {negative_volume}")
                
                # Check time frequency (should be 5 minutes)
                if len(df) > 1:
                    time_diffs = df['date'].diff().dropna()
                    expected_freq = pd.Timedelta(minutes=5)
                    non_5min = (time_diffs != expected_freq).sum()
                    if non_5min > 0:
                        issues.append(f"Non-5min intervals: {non_5min}")
                
                validation['symbol_stats'][symbol] = {
                    'records': len(df),
                    'date_range': (df['date'].min().strftime('%Y-%m-%d'), df['date'].max().strftime('%Y-%m-%d')),
                    'issues': issues
                }
                
                if issues:
                    validation['issues'].extend([f"{symbol}: {issue}" for issue in issues])
                
            except Exception as e:
                validation['issues'].append(f"{symbol}: Error during validation - {str(e)}")
        
        logger.info(f"Validation completed. Found {len(validation['issues'])} issues across {validation['symbols_checked']} symbols")
        return validation
    
    def performance_test(self, operations: dict = None) -> dict:
        """
        Test query performance on the Hive data.
        
        Args:
            operations: Dictionary of operations to test
            
        Returns:
            Dictionary with performance results
        """
        if operations is None:
            operations = {
                'single_symbol_full': ('Load full data for one symbol', lambda: self.get_symbol_data(self.structure['symbols'][0])),
                'single_date_all': ('Load all symbols for one date', lambda: self.get_date_data(self.structure['dates'][len(self.structure['dates'])//2])),
                'symbol_date_range': ('Load symbol with date range', lambda: self.get_symbol_data(self.structure['symbols'][0], 
                                                                                               start_date=self.structure['dates'][0],
                                                                                               end_date=self.structure['dates'][min(30, len(self.structure['dates'])-1)]))
            }
        
        results = {}
        logger.info("Starting performance tests...")
        
        for test_name, (description, operation) in operations.items():
            try:
                import time
                start_time = time.time()
                result = operation()
                end_time = time.time()
                
                duration = end_time - start_time
                record_count = len(result) if hasattr(result, '__len__') else 0
                
                results[test_name] = {
                    'description': description,
                    'duration_seconds': duration,
                    'records_returned': record_count,
                    'records_per_second': record_count / duration if duration > 0 else 0,
                    'success': True
                }
                
                logger.info(f"{test_name}: {duration:.2f}s, {record_count:,} records")
                
            except Exception as e:
                results[test_name] = {
                    'description': description,
                    'error': str(e),
                    'success': False
                }
                logger.error(f"{test_name}: Failed - {e}")
        
        return results


def main():
    parser = argparse.ArgumentParser(description="Analyze Hive-partitioned stock data")
    parser.add_argument('--hive-dir', default='../data_hive_5min',
                       help='Directory with Hive-partitioned data')
    parser.add_argument('--summary', action='store_true',
                       help='Show data structure summary')
    parser.add_argument('--validate', action='store_true',
                       help='Validate data quality')
    parser.add_argument('--performance', action='store_true',
                       help='Run performance tests')
    parser.add_argument('--symbol', 
                       help='Get data for specific symbol')
    parser.add_argument('--date',
                       help='Get data for specific date (YYYY-MM-DD)')
    parser.add_argument('--start-date',
                       help='Start date for symbol query (YYYY-MM-DD)')
    parser.add_argument('--end-date',
                       help='End date for symbol query (YYYY-MM-DD)')
    parser.add_argument('--sample-symbols', type=int, default=10,
                       help='Number of symbols to sample for validation')
    
    args = parser.parse_args()
    
    try:
        analyzer = HiveDataAnalyzer(args.hive_dir)
        
        if args.summary or not any([args.validate, args.performance, args.symbol, args.date]):
            analyzer.print_summary()
        
        if args.validate:
            print("\n" + "="*40)
            print("DATA QUALITY VALIDATION")
            print("="*40)
            validation = analyzer.validate_data_quality(args.sample_symbols)
            
            print(f"Symbols validated: {validation['symbols_checked']}")
            print(f"Total records checked: {validation['total_records']:,}")
            print(f"Issues found: {len(validation['issues'])}")
            
            if validation['issues']:
                print("\nIssues:")
                for issue in validation['issues'][:20]:  # Show first 20 issues
                    print(f"  - {issue}")
                if len(validation['issues']) > 20:
                    print(f"  ... and {len(validation['issues'])-20} more issues")
            else:
                print("✅ No data quality issues found!")
        
        if args.performance:
            print("\n" + "="*40)
            print("PERFORMANCE TESTS")
            print("="*40)
            results = analyzer.performance_test()
            
            for test_name, result in results.items():
                print(f"\n{result['description']}:")
                if result['success']:
                    print(f"  Duration: {result['duration_seconds']:.2f}s")
                    print(f"  Records: {result['records_returned']:,}")
                    print(f"  Rate: {result['records_per_second']:.0f} records/sec")
                else:
                    print(f"  ❌ Failed: {result['error']}")
        
        if args.symbol:
            print(f"\n=== DATA FOR {args.symbol} ===")
            df = analyzer.get_symbol_data(args.symbol, args.start_date, args.end_date)
            if not df.empty:
                print(f"Records: {len(df):,}")
                print(f"Date range: {df['date'].min()} to {df['date'].max()}")
                print(f"Price range: ${df['low'].min():.2f} - ${df['high'].max():.2f}")
                print(f"Average volume: {df['volume'].mean():,.0f}")
                print("\nFirst 10 records:")
                print(df.head(10).to_string(index=False))
                
                # Option to save
                save_file = f"{args.symbol}_data.csv"
                response = input(f"\nSave to {save_file}? (y/N): ")
                if response.lower() == 'y':
                    df.to_csv(save_file, index=False)
                    print(f"Saved {len(df):,} records to {save_file}")
        
        if args.date:
            print(f"\n=== DATA FOR {args.date} ===")
            df = analyzer.get_date_data(args.date)
            if not df.empty:
                print(f"Records: {len(df):,}")
                print(f"Symbols: {df['symbol'].nunique()}")
                print(f"Time range: {df['date'].min()} to {df['date'].max()}")
                
                # Show summary by symbol
                summary = df.groupby('symbol').agg({
                    'close': ['first', 'last', 'min', 'max'],
                    'volume': 'sum'
                }).round(2)
                summary.columns = ['Open', 'Close', 'Low', 'High', 'Volume']
                print(f"\nSummary by symbol (first 20):")
                print(summary.head(20).to_string())
        
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())