#!/usr/bin/env python3
import duckdb
import os

def get_detailed_symbol_info():
    db_path = 'data/duckdb/robust_ohlcv.db'
    
    if os.path.exists(db_path):
        try:
            print(f"Analyzing database: {db_path}")
            conn = duckdb.connect(db_path)
            
            # Get count of symbols
            symbol_count = conn.execute("SELECT COUNT(DISTINCT symbol) as symbol_count FROM ohlcv").fetchone()
            print(f"Total number of symbols: {symbol_count[0]}")
            
            # Get list of symbols with record counts
            symbols_result = conn.execute("""
                SELECT symbol, COUNT(*) as record_count 
                FROM ohlcv 
                GROUP BY symbol 
                ORDER BY symbol
            """).fetchall()
            
            print("\nSymbol details:")
            for row in symbols_result:
                print(f"  {row[0]}: {row[1]} records")
            
            # Get date range
            date_range = conn.execute("""
                SELECT MIN(timestamp), MAX(timestamp) 
                FROM ohlcv
            """).fetchone()
            print(f"\nDate range: {date_range[0]} to {date_range[1]}")
            
            # Get total records
            total_records = conn.execute("SELECT COUNT(*) FROM ohlcv").fetchone()
            print(f"Total records: {total_records[0]}")
            
            conn.close()
        except Exception as e:
            print(f"Error querying {db_path}: {e}")
    else:
        print(f"Database not found: {db_path}")

if __name__ == "__main__":
    get_detailed_symbol_info()