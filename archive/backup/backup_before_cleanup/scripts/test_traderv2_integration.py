#!/usr/bin/env python3
"""Integration test for TraderV2 cache adapter."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from adapters.data.traderv2_cache_adapter import TraderV2CacheAdapter, compare_with_current_system
import pandas as pd

def test_basic_functionality():
    """Test basic adapter functionality."""
    print("🔧 Testing TraderV2 Cache Adapter")
    print("-" * 40)

    try:
        adapter = TraderV2CacheAdapter()

        # Test 1: Get available symbols
        symbols = adapter.get_available_symbols()
        print(f"✅ Available symbols: {len(symbols)}")
        assert len(symbols) == 486, f"Expected 486 symbols, got {len(symbols)}"

        # Test 2: Get symbol data
        axisbank_data = adapter.get_symbol_data('AXISBANK', '2025-07-25', '2025-07-25')
        print(f"✅ AXISBANK data: {len(axisbank_data)} records")
        assert not axisbank_data.empty, "AXISBANK data should not be empty"
        assert 'open' in axisbank_data.columns, "Missing OHLC columns"

        # Test 3: Get symbol metadata
        info = adapter.get_symbol_info('AXISBANK')
        print(f"✅ Symbol info: {info['total_records'] if info else 'N/A'} records")
        assert info is not None, "Symbol info should be available"

        # Test 4: Date range
        date_range = adapter.get_date_range()
        print(f"✅ Date range: {date_range['start_date']} → {date_range['end_date']}")
        assert date_range['start_date'] is not None, "Start date should be available"

        # Test 5: Data summary
        summary = adapter.get_data_summary()
        print(f"✅ Data summary: {summary.get('total_records', 0):,} total records")
        assert summary.get('total_records', 0) == 400153398, f"Record count mismatch: {summary.get('total_records', 0)}"

        print("✅ All basic functionality tests passed!")
        return True

    except Exception as e:
        print(f"❌ Basic functionality test failed: {e}")
        return False

def test_system_comparison():
    """Compare with current AlgoTrading system."""
    print("\n🔄 Testing System Comparison")
    print("-" * 40)

    try:
        comparison = compare_with_current_system()

        print("📊 Comparison Results:")
        print(f"  Cache symbols: {comparison.get('cache_symbols', 0)}")
        print(f"  Current symbols: {comparison.get('current_symbols', 0)}")
        print(f"  Overlapping symbols: {comparison.get('overlap_symbols', 0)}")
        print(f"  Only in cache: {comparison.get('only_in_cache', 0)}")
        print(f"  Only in current: {comparison.get('only_in_current', 0)}")

        if comparison.get('sample_new_symbols'):
            print(f"  Sample new symbols: {', '.join(comparison['sample_new_symbols'][:10])}")

        # Verify data integrity
        assert comparison.get('cache_symbols', 0) == 486, f"Should have 486 cache symbols, got {comparison.get('cache_symbols', 0)}"
        assert comparison.get('cache_has_more_recent_data', False), "Cache should have more recent data"

        print("✅ System comparison successful!")
        return True

    except Exception as e:
        print(f"❌ System comparison failed: {e}")
        return False

def test_query_performance():
    """Test query performance and advanced features."""
    print("\n⚡ Testing Query Performance")
    print("-" * 40)

    try:
        adapter = TraderV2CacheAdapter()

        # Test 1: Complex aggregation query
        import time
        start_time = time.time()

        query = """
            SELECT symbol,
                   strftime(timestamp, '%Y-%m-%d') as date,
                   MIN(low) as low, MAX(high) as high,
                   FIRST(open) as open, LAST(close) as close,
                   SUM(volume) as volume
            FROM market_data
            WHERE symbol IN ('AXISBANK', 'HDFCBANK', 'TCS', 'INFY')
                  AND date_trunc('day', timestamp) >= date_trunc('day', TIMESTAMP '2025-07-01')
                  AND date_trunc('day', timestamp) <= date_trunc('day', TIMESTAMP '2025-07-31')
            GROUP BY symbol, strftime(timestamp, '%Y-%m-%d')
            ORDER BY symbol, date
        """

        daily_data = adapter.execute_query(query)
        query_time = time.time() - start_time

        print(f"✅ Complex query completed in {query_time:.2f} seconds")
        print(f"   Results: {len(daily_data)} daily records")
        print(f"   Symbols: {daily_data['symbol'].nunique()}")
        print(f"   Date range: {daily_data['date'].min()} → {daily_data['date'].max()}")

        # Test 2: Volume analysis
        volume_query = """
            SELECT symbol,
                   AVG(volume) as avg_volume,
                   MAX(volume) as max_volume,
                   COUNT(*) as trading_days
            FROM (
                SELECT symbol,
                       strftime(timestamp, '%Y-%m-%d') as date,
                       SUM(volume) as volume
                FROM market_data
                WHERE date_trunc('day', timestamp) >= date_trunc('day', TIMESTAMP '2025-07-01')
                GROUP BY symbol, strftime(timestamp, '%Y-%m-%d')
            )
            GROUP BY symbol
            ORDER BY avg_volume DESC
            LIMIT 5
        """

        volume_stats = adapter.execute_query(volume_query)
        print("✅ Volume analysis:")
        for _, row in volume_stats.iterrows():
            print(".0f")

        # Performance assertion
        assert query_time < 10, f"Query too slow: {query_time:.2f} seconds"
        assert len(daily_data) > 0, "Should have daily data results"

        print("✅ Performance tests passed!")
        return True

    except Exception as e:
        print(f"❌ Performance test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all integration tests."""
    print("🚀 TraderV2 Cache Integration Test Suite")
    print("=" * 60)

    tests = [
        ("Basic Functionality", test_basic_functionality),
        ("System Comparison", test_system_comparison),
        ("Query Performance", test_query_performance)
    ]

    results = []
    for test_name, test_func in tests:
        print(f"\\n🧪 Running: {test_name}")
        success = test_func()
        results.append((test_name, success))

        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"   Result: {status}")

    # Summary
    print("\\n" + "=" * 60)
    print("📊 TEST SUMMARY")

    passed = sum(1 for _, success in results if success)
    total = len(results)

    for test_name, success in results:
        status = "✅" if success else "❌"
        print(f"   {status} {test_name}")

    print(f"\\n🎯 Overall: {passed}/{total} tests passed")

    if passed == total:
        print("\\n🎉 ALL INTEGRATION TESTS PASSED!")
        print("   TraderV2 Cache Adapter is ready for production use!")
        print("   Start using it in your AlgoTrading strategies today!")
    else:
        print(f"\\n⚠️  {total - passed} test(s) failed. Check implementation before production use.")

    return passed == total

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
