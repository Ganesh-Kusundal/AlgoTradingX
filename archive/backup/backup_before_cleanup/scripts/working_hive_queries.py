#!/usr/bin/env python3
"""
Working examples of querying Hive-partitioned stock data.
Uses glob patterns and proper directory traversal.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import logging
from datetime import datetime, timedelta
import glob

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def read_symbol_data(hive_dir: str, symbol: str) -> pd.DataFrame:
    """Read all data for a specific symbol."""
    pattern = f"{hive_dir}/year=*/month=*/date=*/symbol={symbol}/data.parquet"
    files = glob.glob(pattern)
    
    if not files:
        return pd.DataFrame()
    
    dfs = []
    for file in files:
        try:
            df = pd.read_parquet(file)
            dfs.append(df)
        except Exception as e:
            logger.warning(f"Could not read {file}: {e}")
    
    if not dfs:
        return pd.DataFrame()
    
    result = pd.concat(dfs, ignore_index=True)
    result['date'] = pd.to_datetime(result['date'])
    return result.sort_values('date').reset_index(drop=True)

def read_date_data(hive_dir: str, date: str) -> pd.DataFrame:
    """Read all symbols for a specific date."""
    pattern = f"{hive_dir}/year=*/month=*/date={date}/symbol=*/data.parquet"
    files = glob.glob(pattern)
    
    if not files:
        return pd.DataFrame()
    
    dfs = []
    for file in files:
        try:
            df = pd.read_parquet(file)
            dfs.append(df)
        except Exception as e:
            logger.warning(f"Could not read {file}: {e}")
    
    if not dfs:
        return pd.DataFrame()
    
    result = pd.concat(dfs, ignore_index=True)
    result['date'] = pd.to_datetime(result['date'])
    return result.sort_values(['symbol', 'date']).reset_index(drop=True)

def read_year_data(hive_dir: str, year: str) -> pd.DataFrame:
    """Read all data for a specific year."""
    pattern = f"{hive_dir}/year={year}/month=*/date=*/symbol=*/data.parquet"
    files = glob.glob(pattern)
    
    if not files:
        return pd.DataFrame()
    
    dfs = []
    for file in files:
        try:
            df = pd.read_parquet(file)
            dfs.append(df)
        except Exception as e:
            logger.warning(f"Could not read {file}: {e}")
    
    if not dfs:
        return pd.DataFrame()
    
    result = pd.concat(dfs, ignore_index=True)
    result['date'] = pd.to_datetime(result['date'])
    return result.sort_values(['symbol', 'date']).reset_index(drop=True)

def get_available_symbols(hive_dir: str) -> list:
    """Get list of available symbols."""
    pattern = f"{hive_dir}/year=*/month=*/date=*/symbol=*/data.parquet"
    files = glob.glob(pattern)
    
    symbols = set()
    for file in files:
        parts = Path(file).parts
        for part in parts:
            if part.startswith('symbol='):
                symbols.add(part.split('=')[1])
    
    return sorted(list(symbols))

def get_available_dates(hive_dir: str) -> list:
    """Get list of available dates."""
    pattern = f"{hive_dir}/year=*/month=*/date=*/symbol=*/data.parquet"
    files = glob.glob(pattern)
    
    dates = set()
    for file in files:
        parts = Path(file).parts
        for part in parts:
            if part.startswith('date='):
                dates.add(part.split('=')[1])
    
    return sorted(list(dates))

def working_examples():
    """Show working examples of querying Hive data."""
    
    hive_dir = "data_hive_5min"
    
    if not Path(hive_dir).exists():
        logger.error(f"Hive directory {hive_dir} does not exist. Run conversion first.")
        return
    
    print("="*60)
    print("WORKING HIVE DATA QUERIES")
    print("="*60)
    
    # Get available data
    symbols = get_available_symbols(hive_dir)
    dates = get_available_dates(hive_dir)
    
    print(f"\nAvailable symbols: {symbols}")
    print(f"Available date range: {min(dates) if dates else 'N/A'} to {max(dates) if dates else 'N/A'}")
    print(f"Total dates: {len(dates)}")
    
    if not symbols:
        print("No data available for examples.")
        return
    
    # Example 1: Read all data for first available symbol
    symbol = symbols[0]
    print(f"\n1. Reading all data for symbol: {symbol}")
    start_time = datetime.now()
    df_symbol = read_symbol_data(hive_dir, symbol)
    elapsed = (datetime.now() - start_time).total_seconds()
    
    if len(df_symbol) > 0:
        print(f"   ✅ Loaded {len(df_symbol):,} records in {elapsed:.2f} seconds")
        print(f"   Date range: {df_symbol['date'].min()} to {df_symbol['date'].max()}")
        print(f"   Price range: ${df_symbol['low'].min():.2f} - ${df_symbol['high'].max():.2f}")
        print(f"   Average volume: {df_symbol['volume'].mean():,.0f}")
        
        # Show recent data
        print(f"\n   Recent data (last 5 records):")
        recent = df_symbol.tail().copy()
        recent['date_str'] = recent['date'].dt.strftime('%Y-%m-%d %H:%M')
        print(recent[['date_str', 'open', 'high', 'low', 'close', 'volume']].to_string(index=False))
    else:
        print(f"   ❌ No data found for {symbol}")
    
    # Example 2: Read all symbols for a specific date
    if dates:
        sample_date = dates[len(dates)//2]  # Pick a middle date
        print(f"\n2. Reading all symbols for date: {sample_date}")
        start_time = datetime.now()
        df_date = read_date_data(hive_dir, sample_date)
        elapsed = (datetime.now() - start_time).total_seconds()
        
        if len(df_date) > 0:
            print(f"   ✅ Loaded {len(df_date):,} records for {df_date['symbol'].nunique()} symbols in {elapsed:.2f} seconds")
            
            # Show summary by symbol
            summary = df_date.groupby('symbol').agg({
                'open': 'first',
                'close': 'last',
                'high': 'max',
                'low': 'min',
                'volume': 'sum'
            }).round(2)
            
            # Calculate daily change
            summary['change%'] = ((summary['close'] - summary['open']) / summary['open'] * 100).round(2)
            
            print(f"\n   Summary for {sample_date}:")
            print(summary.head(10).to_string())
        else:
            print(f"   ❌ No data found for {sample_date}")
    
    # Example 3: Time-based analysis
    if len(df_symbol) > 0:
        print(f"\n3. Time-based analysis for {symbol}")
        
        # Resample to hourly data
        df_hourly = df_symbol.set_index('date').resample('H').agg({
            'open': 'first',
            'high': 'max', 
            'low': 'min',
            'close': 'last',
            'volume': 'sum'
        }).dropna().reset_index()
        
        print(f"   ✅ Converted {len(df_symbol):,} 5-minute bars to {len(df_hourly):,} hourly bars")
        
        # Calculate hourly returns
        df_hourly['return_pct'] = df_hourly['close'].pct_change() * 100
        
        # Show statistics
        print(f"   Average hourly return: {df_hourly['return_pct'].mean():.3f}%")
        print(f"   Hourly volatility: {df_hourly['return_pct'].std():.3f}%")
        print(f"   Best hour: {df_hourly['return_pct'].max():.2f}%")
        print(f"   Worst hour: {df_hourly['return_pct'].min():.2f}%")
    
    # Example 4: Volume analysis
    print(f"\n4. Volume analysis across all symbols")
    
    # Read a sample of data from different symbols
    sample_size = min(len(symbols), 3)
    all_data = []
    
    for symbol in symbols[:sample_size]:
        df = read_symbol_data(hive_dir, symbol)
        if len(df) > 0:
            df_sample = df.tail(100).copy()  # Last 100 records
            all_data.append(df_sample)
    
    if all_data:
        combined = pd.concat(all_data, ignore_index=True)
        
        volume_stats = combined.groupby('symbol')['volume'].agg([
            'count', 'mean', 'median', 'std', 'min', 'max'
        ]).round(0)
        
        print(f"   ✅ Volume analysis for {len(all_data)} symbols (recent 100 bars each):")
        print(volume_stats.to_string())

def performance_comparison():
    """Compare query performance across different approaches."""
    
    hive_dir = "data_hive_5min"
    symbols = get_available_symbols(hive_dir)
    
    if not symbols:
        return
    
    print(f"\n" + "="*60)
    print("PERFORMANCE COMPARISON")
    print("="*60)
    
    symbol = symbols[0]
    
    # Method 1: Read all files for a symbol
    print(f"\n1. Reading all data for {symbol}")
    start_time = datetime.now()
    df1 = read_symbol_data(hive_dir, symbol)
    time1 = (datetime.now() - start_time).total_seconds()
    print(f"   Method 1 (all files): {len(df1):,} records in {time1:.2f}s ({len(df1)/time1:.0f} records/sec)")
    
    # Method 2: Read specific year
    if len(df1) > 0:
        available_years = df1['date'].dt.year.unique()
        if len(available_years) > 0:
            year = str(available_years[0])
            print(f"\n2. Reading year {year} for {symbol}")
            start_time = datetime.now()
            df2 = read_year_data(hive_dir, year)
            df2_filtered = df2[df2['symbol'] == symbol]
            time2 = (datetime.now() - start_time).total_seconds()
            print(f"   Method 2 (year filter): {len(df2_filtered):,} records in {time2:.2f}s ({len(df2_filtered)/time2:.0f} records/sec)")
    
    # Method 3: Read recent data only (last month)
    if len(df1) > 0:
        recent_date = df1['date'].max() - timedelta(days=30)
        df3 = df1[df1['date'] >= recent_date]
        print(f"\n3. Recent data analysis (last 30 days)")
        print(f"   Filtered to {len(df3):,} records from {len(df1):,} total")
        
        if len(df3) > 0:
            # Quick statistics
            daily_change = (df3['close'].iloc[-1] - df3['close'].iloc[0]) / df3['close'].iloc[0] * 100
            avg_volume = df3['volume'].mean()
            max_price = df3['high'].max()
            min_price = df3['low'].min()
            
            print(f"   30-day performance: {daily_change:+.2f}%")
            print(f"   Average volume: {avg_volume:,.0f}")
            print(f"   Price range: ${min_price:.2f} - ${max_price:.2f}")

def main():
    """Run all examples."""
    print("Starting working Hive data query examples...")
    
    try:
        working_examples()
        performance_comparison()
        
        print("\n" + "="*60)
        print("SUMMARY - WORKING QUERY PATTERNS")
        print("="*60)
        print("✅ All examples completed successfully!")
        print("\nKey patterns that work:")
        print("1. Use glob.glob() with full paths for wildcard matching")
        print("2. Read individual parquet files and combine with pd.concat()")
        print("3. Filter data after reading for complex queries")
        print("4. Use specific paths when possible for better performance")
        print("5. Process data in chunks for large datasets")
        
        hive_dir = "data_hive_5min"
        symbols = get_available_symbols(hive_dir)
        dates = get_available_dates(hive_dir)
        
        if symbols and dates:
            print(f"\nYour data summary:")
            print(f"- Symbols: {len(symbols)} ({', '.join(symbols[:5])}{'...' if len(symbols) > 5 else ''})")
            print(f"- Date range: {min(dates)} to {max(dates)}")
            print(f"- Total trading days: {len(dates)}")
            
            # Estimate total records
            pattern = f"{hive_dir}/year=*/month=*/date=*/symbol=*/data.parquet"
            files = glob.glob(pattern)
            print(f"- Total partition files: {len(files):,}")
        
    except Exception as e:
        print(f"❌ Examples failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()