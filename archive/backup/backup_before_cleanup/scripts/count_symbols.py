#!/usr/bin/env python3
import duckdb
import os

def count_symbols():
    # Try different database paths
    db_paths = [
        'data/duckdb/robust_ohlcv.db',
        'data/duckdb/ohlcv.db',
        'data/duckdb/parquet_based_ohlcv.db',
        'trading.db'
    ]
    
    for db_path in db_paths:
        if os.path.exists(db_path):
            try:
                print(f"Checking database: {db_path}")
                conn = duckdb.connect(db_path)
                result = conn.execute("SELECT COUNT(DISTINCT symbol) as symbol_count FROM ohlcv").fetchone()
                if result and result[0] > 0:
                    print(f"Number of symbols in {db_path}: {result[0]}")
                    # Also get list of symbols
                    symbols_result = conn.execute("SELECT DISTINCT symbol FROM ohlcv ORDER BY symbol").fetchall()
                    print(f"Symbols: {[row[0] for row in symbols_result]}")
                    conn.close()
                    return result[0]
                conn.close()
            except Exception as e:
                print(f"Error querying {db_path}: {e}")
        else:
            print(f"Database not found: {db_path}")
    
    # If no database has data, try to check parquet files
    print("\nChecking parquet files...")
    try:
        conn = duckdb.connect()
        # Try to mount parquet files and count symbols
        if os.path.exists('data/partitioned'):
            conn.execute("CREATE VIEW temp_data AS SELECT * FROM read_parquet('data/partitioned/**/*.parquet', hive_partitioning=true)")
            result = conn.execute("SELECT COUNT(DISTINCT symbol) as symbol_count FROM temp_data").fetchone()
            print(f"Number of symbols in partitioned data: {result[0] if result else 'Unknown'}")
        else:
            # Check flat parquet files
            import glob
            parquet_files = glob.glob('data/*_minute.parquet')
            symbols = [os.path.basename(f).replace('_minute.parquet', '') for f in parquet_files]
            print(f"Number of symbols in flat parquet files: {len(symbols)}")
            print(f"Symbols: {sorted(symbols)}")
        conn.close()
    except Exception as e:
        print(f"Error checking parquet files: {e}")

if __name__ == "__main__":
    count_symbols()