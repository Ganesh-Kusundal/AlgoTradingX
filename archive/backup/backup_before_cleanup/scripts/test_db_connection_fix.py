import sys
sys.path.insert(0, 'src')

from database.clean_db_manager import init_db, query_data, close_db

def test_connection_handling():
    print("=== Testing Database Connection Handling ===")
    
    # Initialize database
    print("1. Initializing database connection...")
    conn = init_db()
    print("   ✅ Database initialized")
    
    # Run a query
    print("2. Running initial query...")
    df = query_data("SELECT COUNT(*) as count FROM ohlcv WHERE symbol = 'AXISBANK'")
    count = df.iloc[0]['count']
    print(f"   ✅ Query successful: {count:,} records")
    
    # Close the connection manually (simulating the issue)
    print("3. Closing connection manually...")
    close_db()
    print("   ✅ Connection closed")
    
    # Try to run another query (this should reopen the connection)
    print("4. Running query after connection closed (should reopen)...")
    try:
        df2 = query_data("SELECT COUNT(*) as count FROM ohlcv WHERE symbol = 'ADANIENT'")
        count2 = df2.iloc[0]['count']
        print(f"   ✅ Query successful after reconnect: {count2:,} records")
    except Exception as e:
        print(f"   ❌ Query failed: {e}")
        return False
    
    # Close connection again properly
    print("5. Closing connection properly...")
    close_db()
    print("   ✅ Connection closed")
    
    print("\n=== Test Complete ===")
    return True

if __name__ == "__main__":
    success = test_connection_handling()
    if success:
        print("🎉 All tests passed! Connection handling is working correctly.")
    else:
        print("❌ Tests failed. Connection handling needs further work.")