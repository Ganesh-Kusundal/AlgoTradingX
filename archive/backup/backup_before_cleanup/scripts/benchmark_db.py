import time
import statistics
import argparse
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from src.core.data_loader import ConnectionPool

def benchmark_query(pool, query_type, symbol, date, iterations=100):
    times = []
    for _ in range(iterations):
        start = time.perf_counter()
        with pool.acquire() as conn:
            if query_type == 'cpr':
                df = conn.execute(f"SELECT * FROM cpr_view WHERE symbol='{symbol}' AND day = '{date}'").fetchdf()
            elif query_type == 'simple':
                df = conn.execute(f"SELECT * FROM ohlcv WHERE symbol='{symbol}' AND timestamp >= '{date} 00:00:00' LIMIT 100").fetchdf()
            else:
                raise ValueError("Unknown query type")
        end = time.perf_counter()
        times.append(end - start)
        assert not df.empty
    avg = statistics.mean(times)
    sorted_times = sorted(times)
    if len(sorted_times) > 1:
        p95 = sorted_times[int(0.95 * len(sorted_times))]
    else:
        p95 = sorted_times[0]
    print(f"Avg time for {query_type}: {avg:.4f}s")
    print(f"p95: {p95:.4f}s")
    return avg, p95

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--iterations', type=int, default=100)
    parser.add_argument('--query', default='cpr')
    parser.add_argument('--symbol', default='INFY')
    parser.add_argument('--date', default='2015-02-02')
    args = parser.parse_args()

    pool = ConnectionPool(pool_size=5)
    benchmark_query(pool, args.query, args.symbol, args.date, args.iterations)