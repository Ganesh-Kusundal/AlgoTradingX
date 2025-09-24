#!/usr/bin/env python3
"""
Test script for Hive partition conversion.
This script validates the conversion process with a small subset of data.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import logging
import sys
import os
from datetime import datetime, timedelta

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent))
from convert_to_hive_partitioned import HivePartitionConverter

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def create_test_data():
    """Create sample test data for validation."""
    test_dir = Path('test_data_input')
    test_dir.mkdir(exist_ok=True)
    
    # Create sample data for 2 symbols
    symbols = ['TESTSTOCK1', 'TESTSTOCK2']
    
    for symbol in symbols:
        # Create minute data for a few days
        start_date = datetime(2024, 1, 15, 9, 15)  # Start at 9:15 AM
        dates = []
        
        # Generate 3 days of trading data (9:15 AM to 3:30 PM)
        for day in range(3):
            current_date = start_date + timedelta(days=day)
            
            # Trading hours: 9:15 AM to 3:30 PM (375 minutes)
            for minute in range(375):  # 375 minutes in trading session
                dates.append(current_date + timedelta(minutes=minute))
        
        # Create OHLCV data
        n_records = len(dates)
        np.random.seed(42 + hash(symbol) % 1000)  # Consistent random data
        
        base_price = 100.0
        prices = []
        volumes = []
        
        for i in range(n_records):
            # Simple random walk for realistic price movement
            if i == 0:
                price = base_price
            else:
                change = np.random.normal(0, 0.5)  # Small price changes
                price = max(prices[-1] + change, 1.0)  # Ensure positive price
            
            # Generate OHLC around the price
            high = price + np.random.uniform(0, 1)
            low = price - np.random.uniform(0, 1)
            open_price = price + np.random.uniform(-0.5, 0.5)
            close_price = price + np.random.uniform(-0.5, 0.5)
            
            # Ensure OHLC consistency
            high = max(high, open_price, close_price)
            low = min(low, open_price, close_price)
            
            prices.append(close_price)
            volumes.append(int(np.random.uniform(1000, 100000)))
        
        # Create DataFrame
        df = pd.DataFrame({
            'date': dates,
            'open': [p + np.random.uniform(-0.5, 0.5) for p in prices],
            'high': [prices[i] + np.random.uniform(0, 1) for i in range(n_records)],
            'low': [prices[i] - np.random.uniform(0, 1) for i in range(n_records)],
            'close': prices,
            'volume': volumes
        })
        
        # Ensure OHLC consistency
        df['high'] = df[['open', 'high', 'low', 'close']].max(axis=1)
        df['low'] = df[['open', 'high', 'low', 'close']].min(axis=1)
        
        # Save as parquet
        output_file = test_dir / f"{symbol}_minute.parquet"
        df.to_parquet(output_file, index=False)
        logger.info(f"Created test data: {output_file} with {len(df)} records")
    
    return test_dir

def validate_conversion_results(input_dir: Path, output_dir: Path):
    """Validate that the conversion worked correctly."""
    logger.info("Validating conversion results...")
    
    # Get input files
    input_files = list(input_dir.glob("*_minute.parquet"))
    logger.info(f"Found {len(input_files)} input files")
    
    validation_results = {
        'input_files': len(input_files),
        'output_partitions': 0,
        'total_input_records': 0,
        'total_output_records': 0,
        'symbols_validated': 0,
        'errors': []
    }
    
    for input_file in input_files:
        symbol = input_file.stem.replace('_minute', '')
        logger.info(f"Validating {symbol}...")
        
        try:
            # Read input data
            input_df = pd.read_parquet(input_file)
            input_df['date'] = pd.to_datetime(input_df['date'])
            validation_results['total_input_records'] += len(input_df)
            
            # Find corresponding output partitions
            symbol_partitions = []
            for year_dir in output_dir.glob('year=*'):
                for month_dir in year_dir.glob('month=*'):
                    for date_dir in month_dir.glob('date=*'):
                        symbol_dir = date_dir / f'symbol={symbol}'
                        if symbol_dir.exists():
                            data_file = symbol_dir / 'data.parquet'
                            if data_file.exists():
                                symbol_partitions.append(data_file)
            
            if not symbol_partitions:
                validation_results['errors'].append(f"No output partitions found for {symbol}")
                continue
            
            # Read all output partitions for this symbol
            output_dfs = []
            for partition_file in symbol_partitions:
                partition_df = pd.read_parquet(partition_file)
                output_dfs.append(partition_df)
            
            if output_dfs:
                output_df = pd.concat(output_dfs, ignore_index=True)
                output_df['date'] = pd.to_datetime(output_df['date'])
                output_df = output_df.sort_values('date')
            else:
                validation_results['errors'].append(f"No output data found for {symbol}")
                continue
            
            validation_results['total_output_records'] += len(output_df)
            validation_results['output_partitions'] += len(symbol_partitions)
            
            # Validate resampling
            # Input should be 1-minute, output should be 5-minute
            input_freq = input_df['date'].diff().mode()[0]
            output_freq = output_df['date'].diff().mode()[0]
            
            logger.info(f"{symbol}: Input frequency ~{input_freq}, Output frequency ~{output_freq}")
            
            # Check if we have roughly 1/5 the records (allowing for some variance due to market hours)
            expected_ratio = len(output_df) / len(input_df)
            if not (0.1 <= expected_ratio <= 0.5):  # Should be around 0.2 (1/5)
                validation_results['errors'].append(
                    f"{symbol}: Unexpected resampling ratio {expected_ratio:.3f} "
                    f"(input: {len(input_df)}, output: {len(output_df)})"
                )
            
            # Validate OHLCV consistency
            invalid_ohlc = (output_df['high'] < output_df[['open', 'close']].max(axis=1)).sum()
            invalid_ohlc += (output_df['low'] > output_df[['open', 'close']].min(axis=1)).sum()
            
            if invalid_ohlc > 0:
                validation_results['errors'].append(f"{symbol}: {invalid_ohlc} invalid OHLC records")
            
            # Check for negative or zero prices
            invalid_prices = (
                (output_df[['open', 'high', 'low', 'close']] <= 0).any(axis=1).sum()
            )
            if invalid_prices > 0:
                validation_results['errors'].append(f"{symbol}: {invalid_prices} invalid price records")
            
            # Check volumes
            if (output_df['volume'] < 0).any():
                validation_results['errors'].append(f"{symbol}: Negative volume found")
            
            validation_results['symbols_validated'] += 1
            logger.info(f"{symbol}: Validation passed ✓")
            
        except Exception as e:
            validation_results['errors'].append(f"{symbol}: Validation error - {str(e)}")
            logger.error(f"Error validating {symbol}: {e}")
    
    return validation_results

def print_validation_summary(results: dict):
    """Print validation summary."""
    print("\n" + "="*50)
    print("VALIDATION SUMMARY")
    print("="*50)
    print(f"Input files processed: {results['input_files']}")
    print(f"Output partitions created: {results['output_partitions']}")
    print(f"Symbols validated: {results['symbols_validated']}")
    print(f"Total input records: {results['total_input_records']:,}")
    print(f"Total output records: {results['total_output_records']:,}")
    
    if results['total_input_records'] > 0:
        compression_ratio = results['total_output_records'] / results['total_input_records']
        print(f"Compression ratio: {compression_ratio:.3f} (1-min -> 5-min)")
    
    print(f"Validation errors: {len(results['errors'])}")
    
    if results['errors']:
        print("\nERRORS:")
        for error in results['errors']:
            print(f"  - {error}")
    else:
        print("\n✅ All validations passed!")
    
    print("="*50)

def main():
    """Main test function."""
    logger.info("Starting Hive conversion test...")
    
    # Create test data
    test_input_dir = create_test_data()
    test_output_dir = Path('test_data_hive_5min')
    
    try:
        # Initialize converter with test directories
        converter = HivePartitionConverter(
            source_dir=str(test_input_dir),
            target_dir=str(test_output_dir),
            compression='snappy',
            max_workers=2  # Use fewer workers for testing
        )
        
        # Run conversion
        logger.info("Running conversion on test data...")
        converter.process_all_files()
        
        # Print summary
        summary = converter.generate_summary_report()
        print(summary)
        
        # Validate results
        validation_results = validate_conversion_results(test_input_dir, test_output_dir)
        print_validation_summary(validation_results)
        
        # Analyze output structure
        analysis = converter.analyze_output_structure()
        print(f"\n=== OUTPUT STRUCTURE ===")
        print(f"Years: {analysis['years']}")
        print(f"Symbols: {len(analysis['symbols'])}")
        print(f"Total partitions: {analysis['total_partitions']}")
        print(f"Total size: {analysis['total_size_mb']:.1f} MB")
        
        # Show sample partition structure
        if test_output_dir.exists():
            print(f"\n=== SAMPLE DIRECTORY STRUCTURE ===")
            for root, dirs, files in os.walk(test_output_dir):
                level = root.replace(str(test_output_dir), '').count(os.sep)
                indent = ' ' * 2 * level
                print(f"{indent}{os.path.basename(root)}/")
                subindent = ' ' * 2 * (level + 1)
                for file in files:
                    print(f"{subindent}{file}")
        
        # Test reading data back
        logger.info("\nTesting data read-back...")
        test_read_hive_data(test_output_dir)
        
        logger.info("Test completed successfully!")
        return len(validation_results['errors']) == 0
        
    except Exception as e:
        logger.error(f"Test failed: {e}")
        return False
    
    finally:
        # Cleanup test data
        import shutil
        if test_input_dir.exists():
            shutil.rmtree(test_input_dir)
        if test_output_dir.exists():
            shutil.rmtree(test_output_dir)
        logger.info("Test data cleaned up")

def test_read_hive_data(hive_dir: Path):
    """Test reading data from Hive partitions."""
    logger.info("Testing Hive partition reading...")
    
    # Find a sample partition
    sample_file = None
    for root, dirs, files in os.walk(hive_dir):
        for file in files:
            if file.endswith('.parquet'):
                sample_file = Path(root) / file
                break
        if sample_file:
            break
    
    if sample_file:
        df = pd.read_parquet(sample_file)
        logger.info(f"Successfully read partition: {sample_file}")
        logger.info(f"Sample data shape: {df.shape}")
        logger.info(f"Columns: {df.columns.tolist()}")
        logger.info(f"Date range: {df['date'].min()} to {df['date'].max()}")
        
        # Test reading multiple partitions
        parquet_files = list(hive_dir.glob('**/*.parquet'))
        if len(parquet_files) > 1:
            dfs = [pd.read_parquet(f) for f in parquet_files[:3]]  # Read first 3
            combined = pd.concat(dfs, ignore_index=True)
            logger.info(f"Successfully combined {len(dfs)} partitions into {len(combined)} records")
    else:
        logger.warning("No parquet files found for read test")

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)