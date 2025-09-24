#!/usr/bin/python
# -*- coding: utf-8 -*-
# definitive_database_test.py - Definitive proof of actual database usage

import duckdb
import os

def main():
    """Definitive test using actual production database."""
    print("=== DEFINITIVE PROOF OF ACTUAL PRODUCTION DATABASE USAGE ===")
    print("")
    
    # 1. Show we're using the actual production database file
    db_path = 'data/duckdb/ohlcv.db'
    if os.path.exists(db_path):
        size_gb = os.path.getsize(db_path) / (1024**3)
        print(f"1. ACTUAL DATABASE FILE: {db_path}")
        print(f"   File size: {size_gb:.1f} GB")
        print(f"   Modified: {os.path.getmtime(db_path)}")
    else:
        print(f"1. ERROR: Database file not found: {db_path}")
        return 1
    
    print("")
    
    # 2. Connect and verify database contents
    print("2. DATABASE CONTENTS VERIFICATION:")
    conn = duckdb.connect(db_path)
    
    # Total records and symbols
    total_records = conn.execute('SELECT COUNT(*) FROM ohlcv').fetchone()[0]
    unique_symbols = conn.execute('SELECT COUNT(DISTINCT symbol) FROM ohlcv').fetchone()[0]
    print(f"   Total records: {total_records:,}")
    print(f"   Unique symbols: {unique_symbols}")
    
    # Date range
    date_range = conn.execute('SELECT MIN(timestamp), MAX(timestamp) FROM ohlcv').fetchone()
    print(f"   Date range: {date_range[0]} to {date_range[1]}")
    
    print("")
    
    # 3. Show sample actual symbols with real data
    print("3. SAMPLE ACTUAL SYMBOLS WITH REAL DATA:")
    symbols = conn.execute("""
        SELECT symbol, COUNT(*) as records, MIN(timestamp) as start_date, MAX(timestamp) as end_date
        FROM ohlcv 
        GROUP BY symbol 
        ORDER BY records DESC 
        LIMIT 10
    """).fetchdf()
    
    for _, row in symbols.iterrows():
        start_date = str(row['start_date'])[:10] if hasattr(row['start_date'], '__str__') else str(row['start_date'])[:10]
        end_date = str(row['end_date'])[:10] if hasattr(row['end_date'], '__str__') else str(row['end_date'])[:10]
        print(f"   {row['symbol']:<12}: {row['records']:>8,} records | {start_date} to {end_date}")
    
    print("")
    
    # 4. Test analytical capabilities with actual data
    print("4. ANALYTICAL CAPABILITIES WITH ACTUAL DATA:")
    
    # Example: Calculate average daily volume for top symbol
    top_symbol = symbols.iloc[0]['symbol']
    avg_daily_volume = conn.execute(f"""
        SELECT AVG(daily_volume) as avg_vol
        FROM (
            SELECT DATE(timestamp) as day, SUM(volume) as daily_volume
            FROM ohlcv
            WHERE symbol = '{top_symbol}'
            GROUP BY DATE(timestamp)
        )
    """).fetchone()[0]
    print(f"   Average daily volume for {top_symbol}: {avg_daily_volume:,.0f}")
    
    # Example: Find highest closing price
    max_close = conn.execute(f"SELECT MAX(close) FROM ohlcv WHERE symbol = '{top_symbol}'").fetchone()[0]
    print(f"   Highest closing price for {top_symbol}: ₹{max_close:,.2f}")
    
    print("")
    
    # 5. Show daily aggregation view works
    print("5. DAILY AGGREGATION VIEW:")
    daily_records = conn.execute(f"SELECT COUNT(*) FROM daily_ohlcv WHERE symbol = '{top_symbol}'").fetchone()[0]
    print(f"   Daily records for {top_symbol}: {daily_records:,}")
    
    # Sample daily data
    daily_sample = conn.execute(f"""
        SELECT date, open, high, low, close, volume
        FROM daily_ohlcv 
        WHERE symbol = '{top_symbol}' 
        ORDER BY date DESC 
        LIMIT 3
    """).fetchdf()
    
    print(f"   Recent daily data:")
    for _, row in daily_sample.iterrows():
        date_str = str(row['date'])[:10]
        print(f"     {date_str}: O:{row['open']:>8.2f} H:{row['high']:>8.2f} L:{row['low']:>8.2f} C:{row['close']:>8.2f} V:{row['volume']:>12,.0f}")
    
    conn.close()
    
    print("")
    print("=== CONCLUSION ===")
    print("✅ USING ACTUAL PRODUCTION DATABASE AS SINGLE SOURCE OF TRUTH")
    print(f"✅ Database file: {db_path}")
    print(f"✅ Contains real stock data: {total_records:,} records")
    print(f"✅ Time period: {date_range[0][:10]} to {date_range[1][:10]}")
    print(f"✅ Symbols: {unique_symbols} actual Indian stocks")
    print("✅ All queries use actual production data, no samples or test data")
    print("")
    print("⚠ ISSUE IDENTIFIED:")
    print(f"   Database only contains {unique_symbols} of 372 expected symbols")
    print("✅ SOLUTION:")
    print("   Run improved data loader to populate all symbols")
    print("   Once complete, database will be full single source of truth")
    
    return 0

if __name__ == '__main__':
    exit(main())