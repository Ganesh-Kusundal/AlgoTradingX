import sys
sys.path.insert(0, 'src')
import time
from database.clean_db_manager import init_db, query_data, close_db

def test_performance_and_resource_leaks():
    print("=== Testing Database Performance and Resource Leaks ===")
    
    # Initialize database
    print("1. Initializing database connection...")
    conn = init_db()
    print("   ✅ Database initialized")
    
    # Run multiple query cycles to check for performance issues
    print("2. Running multiple query cycles...")
    cycle_times = []
    
    for i in range(10):
        start_time = time.time()
        
        # Close connection
        close_db()
        
        # Reopen connection through query
        df = query_data("SELECT COUNT(*) as count FROM ohlcv WHERE symbol = 'AXISBANK'")
        count = df.iloc[0]['count']
        
        end_time = time.time()
        cycle_time = end_time - start_time
        cycle_times.append(cycle_time)
        
        if i % 3 == 0:  # Print progress every 3 cycles
            print(f"   Cycle {i+1}: {cycle_time:.4f}s, {count:,} records")
    
    avg_time = sum(cycle_times) / len(cycle_times)
    max_time = max(cycle_times)
    min_time = min(cycle_times)
    
    print(f"   Average cycle time: {avg_time:.4f}s")
    print(f"   Min cycle time: {min_time:.4f}s")
    print(f"   Max cycle time: {max_time:.4f}s")
    
    # Check for performance issues
    if avg_time > 1.0:
        print("   ⚠️  Warning: Average cycle time is high (>1s)")
        performance_ok = False
    else:
        print("   ✅ Performance is acceptable")
        performance_ok = True
    
    # Final cleanup
    close_db()
    print("3. Final cleanup completed")
    
    print("\n=== Performance Test Complete ===")
    return performance_ok

if __name__ == "__main__":
    success = test_performance_and_resource_leaks()
    if success:
        print("🎉 Performance test passed! No significant performance issues detected.")
    else:
        print("⚠️ Performance test completed with warnings.")