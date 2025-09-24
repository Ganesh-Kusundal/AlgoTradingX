#!/usr/bin/env python3
"""
Example queries for Hive-partitioned stock data.
Demonstrates various ways to query the converted data efficiently.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import logging
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def example_queries():
    """Show various examples of querying Hive-partitioned data."""
    
    hive_dir = "data_hive_5min"
    
    if not Path(hive_dir).exists():
        logger.error(f"Hive directory {hive_dir} does not exist. Run conversion first.")
        return
    
    print("="*60)
    print("HIVE DATA QUERY EXAMPLES")
    print("="*60)
    
    # Example 1: Read all data for a specific symbol
    print("\n1. Read all data for a specific symbol (RELIANCE)")
    try:
        start_time = datetime.now()
        df_symbol = pd.read_parquet(f'{hive_dir}/year=*/month=*/date=*/symbol=RELIANCE')
        elapsed = (datetime.now() - start_time).total_seconds()
        
        if len(df_symbol) > 0:
            print(f"   ✅ Loaded {len(df_symbol):,} records in {elapsed:.2f} seconds")
            print(f"   Date range: {df_symbol['date'].min()} to {df_symbol['date'].max()}")
            print(f"   Price range: ${df_symbol['low'].min():.2f} - ${df_symbol['high'].max():.2f}")
        else:
            print(f"   ⚠️ No data found for RELIANCE")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Example 2: Read specific year
    print("\n2. Read all symbols for year 2024")
    try:
        start_time = datetime.now()
        df_year = pd.read_parquet(f'{hive_dir}/year=2024/month=*/date=*')
        elapsed = (datetime.now() - start_time).total_seconds()
        
        if len(df_year) > 0:
            print(f"   ✅ Loaded {len(df_year):,} records for {df_year['symbol'].nunique()} symbols in {elapsed:.2f} seconds")
            print(f"   Date range: {df_year['date'].min()} to {df_year['date'].max()}")
            print(f"   Symbols: {', '.join(sorted(df_year['symbol'].unique()))}")
        else:
            print(f"   ⚠️ No data found for 2024")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Example 3: Read specific month
    print("\n3. Read all symbols for January 2024")
    try:
        start_time = datetime.now()
        df_month = pd.read_parquet(f'{hive_dir}/year=2024/month=01/date=*')
        elapsed = (datetime.now() - start_time).total_seconds()
        
        if len(df_month) > 0:
            print(f"   ✅ Loaded {len(df_month):,} records for {df_month['symbol'].nunique()} symbols in {elapsed:.2f} seconds")
            print(f"   Date range: {df_month['date'].min()} to {df_month['date'].max()}")
        else:
            print(f"   ⚠️ No data found for January 2024")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Example 4: Read specific date
    print("\n4. Read all symbols for specific date (2024-01-15)")
    try:
        start_time = datetime.now()
        df_date = pd.read_parquet(f'{hive_dir}/year=2024/month=01/date=2024-01-15')
        elapsed = (datetime.now() - start_time).total_seconds()
        
        if len(df_date) > 0:
            print(f"   ✅ Loaded {len(df_date):,} records for {df_date['symbol'].nunique()} symbols in {elapsed:.2f} seconds")
            
            # Show top performers for the day
            daily_returns = df_date.groupby('symbol').apply(
                lambda x: ((x['close'].iloc[-1] - x['open'].iloc[0]) / x['open'].iloc[0] * 100)
            ).sort_values(ascending=False)
            
            print(f"   Top 5 performers that day:")
            for symbol, return_pct in daily_returns.head().items():
                print(f"     {symbol}: {return_pct:+.2f}%")
        else:
            print(f"   ⚠️ No data found for 2024-01-15")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Example 5: Efficient symbol analysis with date range
    print("\n5. Symbol analysis with date filtering")
    try:
        # Find a symbol to analyze from available data
        sample_partitions = list(Path(hive_dir).glob('year=*/month=*/date=*/symbol=*'))
        if sample_partitions:
            symbol = sample_partitions[0].name.split('=')[1]
            
            # Read last 30 days of data for this symbol
            start_time = datetime.now()
            df_analysis = pd.read_parquet(f'{hive_dir}/year=*/month=*/date=*/symbol={symbol}')
            elapsed = (datetime.now() - start_time).total_seconds()
            
            if len(df_analysis) > 0:
                df_analysis['date'] = pd.to_datetime(df_analysis['date'])
                df_analysis = df_analysis.sort_values('date')
                
                # Get last 30 days
                cutoff_date = df_analysis['date'].max() - timedelta(days=30)
                df_recent = df_analysis[df_analysis['date'] >= cutoff_date]
                
                print(f"   ✅ Analyzed {symbol}: {len(df_recent):,} records in last 30 days ({elapsed:.2f}s)")
                
                # Calculate some metrics
                price_change = (df_recent['close'].iloc[-1] - df_recent['close'].iloc[0]) / df_recent['close'].iloc[0] * 100
                avg_volume = df_recent['volume'].mean()
                volatility = df_recent['close'].pct_change().std() * 100
                
                print(f"     Price change: {price_change:+.2f}%")
                print(f"     Average volume: {avg_volume:,.0f}")
                print(f"     Volatility: {volatility:.2f}%")
        else:
            print(f"   ⚠️ No symbol data found")
    except Exception as e:
        print(f"   ❌ Error: {e}")

def demonstrate_aggregations():
    """Show examples of aggregating Hive data."""
    
    hive_dir = "data_hive_5min"
    
    print("\n" + "="*60)
    print("AGGREGATION EXAMPLES")
    print("="*60)
    
    # Example 1: Daily OHLCV from 5-minute data
    print("\n1. Convert 5-minute data to daily OHLCV")
    try:
        # Read data for a recent month
        df = pd.read_parquet(f'{hive_dir}/year=2024/month=*/date=*')
        
        if len(df) > 0:
            df['date'] = pd.to_datetime(df['date'])
            df['date_only'] = df['date'].dt.date
            
            # Group by symbol and date to create daily bars
            daily_ohlcv = df.groupby(['symbol', 'date_only']).agg({
                'open': 'first',
                'high': 'max', 
                'low': 'min',
                'close': 'last',
                'volume': 'sum'
            }).reset_index()
            
            print(f"   ✅ Created {len(daily_ohlcv):,} daily bars from {len(df):,} 5-minute bars")
            print(f"   Symbols: {daily_ohlcv['symbol'].nunique()}")
            print(f"   Date range: {daily_ohlcv['date_only'].min()} to {daily_ohlcv['date_only'].max()}")
            
            # Show sample
            sample_symbol = daily_ohlcv['symbol'].iloc[0]
            sample_data = daily_ohlcv[daily_ohlcv['symbol'] == sample_symbol].head()
            print(f"\n   Sample daily data for {sample_symbol}:")
            print(sample_data[['date_only', 'open', 'high', 'low', 'close', 'volume']].to_string(index=False))
        else:
            print("   ⚠️ No data found for 2024")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Example 2: Market summary statistics
    print("\n2. Market summary statistics")
    try:
        # Read a smaller dataset for analysis
        df = pd.read_parquet(f'{hive_dir}/year=2024/month=01/date=*')
        
        if len(df) > 0:
            # Calculate daily returns for each symbol
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values(['symbol', 'date'])
            
            # Group by symbol to get daily close prices
            daily_closes = df.groupby(['symbol', df['date'].dt.date])['close'].last().reset_index()
            daily_closes.columns = ['symbol', 'date', 'close']
            
            # Calculate returns
            symbol_returns = daily_closes.groupby('symbol')['close'].pct_change().groupby(daily_closes['symbol']).agg({
                'mean': lambda x: x.mean() * 252 * 100,  # Annualized return %
                'std': lambda x: x.std() * np.sqrt(252) * 100,  # Annualized volatility %
                'count': 'count'
            }).round(2)
            
            symbol_returns.columns = ['Annual_Return_%', 'Annual_Volatility_%', 'Days']
            symbol_returns = symbol_returns[symbol_returns['Days'] >= 10]  # Filter symbols with enough data
            
            print(f"   ✅ Calculated statistics for {len(symbol_returns)} symbols")
            print("\n   Top 10 performers (annualized return):")
            top_performers = symbol_returns.sort_values('Annual_Return_%', ascending=False).head(10)
            print(top_performers.to_string())
            
        else:
            print("   ⚠️ No data found")
    except Exception as e:
        print(f"   ❌ Error: {e}")

def memory_efficient_queries():
    """Show memory-efficient ways to query large datasets."""
    
    hive_dir = "data_hive_5min"
    
    print("\n" + "="*60)
    print("MEMORY-EFFICIENT QUERY EXAMPLES")
    print("="*60)
    
    # Example 1: Process data in chunks
    print("\n1. Process large dataset in chunks")
    try:
        # Get list of all symbol directories
        symbol_dirs = list(Path(hive_dir).glob('year=*/month=*/date=*/symbol=*'))
        unique_symbols = set(d.name.split('=')[1] for d in symbol_dirs)
        
        print(f"   Found {len(unique_symbols)} unique symbols")
        
        # Process symbols in batches
        batch_size = 5
        total_records = 0
        
        for i in range(0, min(len(unique_symbols), batch_size)):  # Process first 5 symbols
            symbol = list(unique_symbols)[i]
            try:
                df = pd.read_parquet(f'{hive_dir}/year=*/month=*/date=*/symbol={symbol}')
                total_records += len(df)
                print(f"     {symbol}: {len(df):,} records")
            except Exception as e:
                print(f"     {symbol}: Error - {e}")
        
        print(f"   ✅ Processed {batch_size} symbols, {total_records:,} total records")
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Example 2: Column-specific queries
    print("\n2. Read only specific columns")
    try:
        # Read only closing prices and volumes
        df_subset = pd.read_parquet(
            f'{hive_dir}/year=2024/month=01/date=*',
            columns=['date', 'symbol', 'close', 'volume']
        )
        
        if len(df_subset) > 0:
            print(f"   ✅ Read {len(df_subset):,} records with only 4 columns")
            print(f"   Memory usage reduced by reading only required columns")
            print(f"   Average close: ${df_subset['close'].mean():.2f}")
            print(f"   Average volume: {df_subset['volume'].mean():,.0f}")
        else:
            print("   ⚠️ No data found")
            
    except Exception as e:
        print(f"   ❌ Error: {e}")

def main():
    """Run all examples."""
    print("Starting Hive data query examples...")
    
    try:
        example_queries()
        demonstrate_aggregations() 
        memory_efficient_queries()
        
        print("\n" + "="*60)
        print("SUMMARY")
        print("="*60)
        print("✅ All examples completed successfully!")
        print("\nKey takeaways:")
        print("- Use specific year/month/date paths for faster queries")
        print("- Hive partitioning enables efficient data filtering")
        print("- Read only required columns to save memory")
        print("- Process large datasets in batches")
        print("- 5-minute data can be easily aggregated to higher timeframes")
        
    except Exception as e:
        print(f"❌ Example failed: {e}")

if __name__ == "__main__":
    main()