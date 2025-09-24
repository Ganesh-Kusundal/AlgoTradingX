import time
import argparse
import pandas as pd
from src.infrastructure.database_manager import # # mount_data no longer needed - data pre-mounted no longer needed - data pre-mounted, get_database_manager().execute_custom_query
from src.infrastructure.database_manager import DBManager

def benchmark_db(subset_symbols=None):
    start = time.time()
    # # mount_data no longer needed - data pre-mounted no longer needed - data pre-mounted(subset_symbols=subset_symbols)
    mount_time = time.time() - start
    print(f"Mount time: {mount_time:.2f}s")
    
    start = time.time()
    df = get_database_manager().execute_custom_query('SELECT * FROM "AXISBANK" LIMIT 1000')
    query_time = time.time() - start
    print(f"Query time (sample): {query_time:.2f}s")
    
    start = time.time()
    count = get_database_manager().execute_custom_query('SELECT COUNT(*) FROM "AXISBANK"')
    count_time = time.time() - start
    print(f"Count time: {count_time:.2f}s")
    
    print("Benchmark complete with real data (subset if specified).")

def benchmark_partitioned():
    db = DBManager()
    symbols = ['AXISBANK']
    start, end = '2023-01-01', '2023-01-31'
    
    start_time = time.time()
    bars_part = db.get_bars_partitioned(symbols, start, end)
    part_time = time.time() - start_time
    print(f"Partitioned load: {len(bars_part)} rows in {part_time:.2f}s")
    
    # Flat benchmark (stub if no flat)
    start_time = time.time()
    # Assume flat_load function
    bars_flat = pd.DataFrame()  # Stub
    flat_time = time.time() - start_time
    print(f"Flat load: {len(bars_flat)} rows in {flat_time:.2f}s")
    assert part_time < flat_time * 0.7  # 30% faster

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--subset', nargs='*', help='Subset symbols for fast test')
    parser.add_argument('--benchmark-partitioned', action='store_true')
    args = parser.parse_args()
    subset = args.subset if args.subset else None
    benchmark_db(subset)
    if args.benchmark_partitioned:
        benchmark_partitioned()
