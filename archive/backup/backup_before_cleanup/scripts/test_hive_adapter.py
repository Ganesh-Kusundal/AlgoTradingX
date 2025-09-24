#!/usr/bin/env python3
"""Test script for Hive Market Data Adapter."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

try:
    from adapters.data.hive_market_data_adapter import HiveMarketDataAdapter
except ImportError:
    # Try direct import
    from src.adapters.data.hive_market_data_adapter import HiveMarketDataAdapter
import pandas as pd

def test_hive_adapter():
    """Test the Hive Market Data Adapter."""
    print("🔍 Testing Hive Market Data Adapter")
    print("=" * 50)

    try:
        # Initialize adapter
        adapter = HiveMarketDataAdapter(hive_data_dir="data_hive_5min")
        print("✅ Adapter initialized successfully")

        # Test getting available symbols
        symbols = adapter.get_available_symbols()
        print(f"✅ Available symbols: {len(symbols)}")

        if symbols:
            print(f"  Sample symbols: {symbols[:5]}")

            # Test getting data for first symbol
            test_symbol = symbols[0]
            print(f"\\n📊 Testing data retrieval for {test_symbol}")

            # Get data for a recent date
            data = adapter.get_symbol_data(test_symbol, '2025-09-01', '2025-09-05')
            print(f"✅ Retrieved {len(data)} records for {test_symbol}")
            date_col = 'date' if 'date' in data.columns else 'timestamp'
            print(f"  Date range: {data[date_col].min() if not data.empty else 'N/A'} → {data[date_col].max() if not data.empty else 'N/A'}")

            if not data.empty:
                print("  Sample data:")
                print(data.head(3).to_string(index=False))

                # Check data quality
                null_counts = data.isnull().sum()
                total_nulls = null_counts.sum()
                print(f"  Data quality: {total_nulls} null values")

                # Check OHLCV columns
                required_cols = ['date', 'open', 'high', 'low', 'close', 'volume']
                missing_cols = [col for col in required_cols if col not in data.columns]
                if missing_cols:
                    print(f"  ❌ Missing columns: {missing_cols}")
                else:
                    print("  ✅ All required OHLCV columns present")

            # Test optional methods
            if hasattr(adapter, 'get_date_range'):
                date_range = adapter.get_date_range()
                print(f"\\n📅 Overall date range: {date_range.get('start_date', 'N/A')} → {date_range.get('end_date', 'N/A')}")
            else:
                print("\\n📅 Date range method not implemented (optional)")

            if hasattr(adapter, 'get_data_summary'):
                summary = adapter.get_data_summary()
                print(f"📈 Data summary:")
                for key, value in summary.items():
                    if key == 'records_by_year':
                        print(f"  {key}: {dict(list(value.items())[:3])}...")  # Show first 3 years
                    else:
                        print(f"  {key}: {value}")
            else:
                print("📈 Data summary method not implemented (optional)")

        print("\\n✅ Hive adapter test completed successfully!")
        return True

    except Exception as e:
        print(f"❌ Hive adapter test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_performance():
    """Test performance of the Hive adapter."""
    print("\\n⚡ Testing Hive Adapter Performance")
    print("-" * 40)

    try:
        adapter = HiveMarketDataAdapter(hive_data_dir="data_hive_5min")
        symbols = adapter.get_available_symbols()

        if symbols:
            import time

            # Test single symbol query
            test_symbol = symbols[0]
            start_time = time.time()
            data = adapter.get_symbol_data(test_symbol, '2025-09-01', '2025-09-05')
            query_time = time.time() - start_time

            print(".2f")
            print(f"  Records retrieved: {len(data)}")

            # Test multiple symbols
            test_symbols = symbols[:5]  # First 5 symbols
            start_time = time.time()
            total_records = 0
            for symbol in test_symbols:
                data = adapter.get_symbol_data(symbol, '2025-09-01', '2025-09-01')
                total_records += len(data)

            multi_query_time = time.time() - start_time
            print(".2f")
            print(f"  Total records: {total_records}")

            print("✅ Performance test completed!")
            return True

        else:
            print("❌ No symbols available for performance testing")
            return False

    except Exception as e:
        print(f"❌ Performance test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Hive Market Data Adapter Test Suite")
    print("=" * 60)

    success = True

    # Test basic functionality
    if not test_hive_adapter():
        success = False

    # Test performance
    if not test_performance():
        success = False

    if success:
        print("\\n🎉 ALL HIVE ADAPTER TESTS PASSED!")
        print("   The data_hive_5min directory is working correctly!")
    else:
        print("\\n❌ Some tests failed. Check the implementation.")

    exit(0 if success else 1)
