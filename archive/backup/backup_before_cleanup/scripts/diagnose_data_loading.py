#!/usr/bin/python
# -*- coding: utf-8 -*-
# diagnose_data_loading.py - Diagnostic script to identify data loading issues

import sys
import os
from pathlib import Path
import duckdb
import logging
from typing import List
import glob

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DUCKDB_DB_PATH = 'data/duckdb/ohlcv.db'

def diagnose_data_loading():
    """Comprehensive diagnosis of data loading issues."""
    print("=== DATA LOADING DIAGNOSIS REPORT ===")
    print()
    
    # 1. Check data directory and files
    print("1. DATA DIRECTORY ANALYSIS")
    data_dir = Path('data')
    if not data_dir.exists():
        print("   ❌ Data directory 'data/' does not exist")
        return
    
    all_parquet_files = list(data_dir.glob("*_minute.parquet"))
    print(f"   ✅ Data directory exists: {data_dir}")
    print(f"   📊 Found {len(all_parquet_files)} parquet files")
    
    if len(all_parquet_files) == 0:
        print("   ❌ No *_minute.parquet files found")
        return
    
    # Extract symbols from filenames
    symbols_from_files = [f.stem.replace('_minute', '') for f in all_parquet_files]
    unique_symbols = sorted(set(symbols_from_files))
    print(f"   🔢 Unique symbols from filenames: {len(unique_symbols)}")
    print(f"   📝 Sample symbols: {unique_symbols[:10]}")
    print()
    
    # 2. Check database connectivity
    print("2. DATABASE CONNECTIVITY CHECK")
    try:
        if not Path(DUCKDB_DB_PATH).exists():
            print(f"   ⚠️  Database file does not exist: {DUCKDB_DB_PATH}")
            print("   💡 Run a data loader first to create the database")
            return
        
        conn = duckdb.connect(DUCKDB_DB_PATH)
        print(f"   ✅ Connected to database: {DUCKDB_DB_PATH}")
        
        # Check if ohlcv table exists
        table_check = conn.execute("SELECT name FROM duckdb_tables WHERE name = 'ohlcv'").fetchone()
        if table_check:
            print("   ✅ ohlcv table exists")
        else:
            print("   ❌ ohlcv table missing - database not initialized")
            conn.close()
            return
        
        # Get loaded symbols
        loaded_symbols_df = conn.execute("SELECT DISTINCT symbol FROM ohlcv ORDER BY symbol").fetchdf()
        loaded_symbols = loaded_symbols_df['symbol'].tolist() if not loaded_symbols_df.empty else []
        print(f"   📊 Loaded symbols in database: {len(loaded_symbols)}")
        print(f"   📝 Sample loaded symbols: {loaded_symbols[:10] if loaded_symbols else 'None'}")
        
        # Total records
        total_records = conn.execute("SELECT COUNT(*) FROM ohlcv").fetchone()[0]
        print(f"   📈 Total records in database: {total_records:,}")
        
        conn.close()
        print()
        
    except Exception as e:
        print(f"   ❌ Database connection failed: {e}")
        return
    
    # 3. Compare file symbols vs database symbols
    print("3. SYMBOL COVERAGE ANALYSIS")
    missing_symbols = [s for s in unique_symbols if s not in loaded_symbols]
    loaded_from_files = [s for s in unique_symbols if s in loaded_symbols]
    
    print(f"   ✅ Symbols loaded from files: {len(loaded_from_files)}")
    print(f"   ❌ Symbols missing in database: {len(missing_symbols)}")
    print(f"   📊 Coverage: {(len(loaded_from_files)/len(unique_symbols)*100):.1f}%")
    
    if missing_symbols:
        print(f"   🚨 First 10 missing symbols: {missing_symbols[:10]}")
        print("   💡 Run the data loader to populate missing symbols")
    else:
        print("   🎉 All symbols loaded successfully!")
    
    print()
    
    # 4. Check sample file content
    print("4. SAMPLE FILE VALIDATION")
    if all_parquet_files:
        sample_file = all_parquet_files[0]
        try:
            sample_df = pd.read_parquet(sample_file)
            symbol = sample_file.stem.replace('_minute', '')
            print(f"   📁 Sample file: {sample_file.name}")
            print(f"   🔢 Symbol: {symbol}")
            print(f"   📏 Records: {len(sample_df):,}")
            print(f"   📅 Date range: {sample_df['timestamp'].min()} to {sample_df['timestamp'].max()}")
            print(f"   📊 Columns: {list(sample_df.columns)}")
            
            # Check data quality
            null_counts = sample_df.isnull().sum()
            if null_counts.sum() > 0:
                print(f"   ⚠️  Null values: {dict(null_counts[null_counts > 0])}")
            else:
                print("   ✅ No null values")
                
            # Check price/volume ranges
            price_cols = ['open', 'high', 'low', 'close']
            if all(col in sample_df.columns for col in price_cols):
                prices = sample_df[price_cols].abs().min()
                if (prices > 0).all():
                    print(f"   💰 Price range: ₹{sample_df['close'].min():.2f} - ₹{sample_df['close'].max():.2f}")
                else:
                    print("   ⚠️  Zero/negative prices detected")
            
            volume_min = sample_df['volume'].min() if 'volume' in sample_df.columns else 0
            if volume_min >= 0:
                print(f"   📈 Volume range: {sample_df['volume'].min():,} - {sample_df['volume'].max():,}")
            else:
                print("   ⚠️  Negative volumes detected")
                
        except Exception as e:
            print(f"   ❌ Error reading sample file: {e}")
    else:
        print("   ❌ No parquet files to validate")
    
    print()
    
    # 5. Recommendations
    print("5. RECOMMENDATIONS")
    if len(loaded_symbols) < len(unique_symbols):
        print("   🔧 Run the data loader to populate all symbols:")
        print("   $ python3 src/fixed_complete_data_loader.py --dir data --db-path data/duckdb/ohlcv.db")
        print()
        print("   Or use the CLI:")
        print("   $ python3 src/fixed_complete_data_loader.py load --dir data")
    else:
        print("   ✅ Data loading appears complete")
    
    if len(unique_symbols) < 100:
        print("   📁 Check if all parquet files are in data/ directory")
        print("   Expected: 100+ *_minute.parquet files")
    
    print("=== DIAGNOSIS COMPLETE ===")

if __name__ == '__main__':
    diagnose_data_loading()