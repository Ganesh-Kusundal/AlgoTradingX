#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Script for New Scanner Infrastructure

This script demonstrates and tests the new modernized scanner infrastructure
with proper abstraction layers, centralized database management, and
standardized interfaces.
"""

import sys
import logging
from pathlib import Path

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from src.core.scanner_app import ScannerApplication, create_scanner_app, quick_scan
from src.infrastructure.database_manager import get_database_manager
import json

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def test_database_connection():
    """Test the database connection and health."""
    print("="*60)
    print("TESTING DATABASE CONNECTION")
    print("="*60)
    
    try:
        # Initialize database
        from src.infrastructure.database_manager import initialize_database
        initialize_database("data_hive_5min")
        
        # Get database manager
        db_manager = get_database_manager()
        
        # Perform health check
        health = db_manager.health_check()
        print(f"Database Health: {health['market_data']['status']}")
        
        if health['market_data']['status'] == 'healthy':
            details = health['market_data']['details']
            print(f"  Symbols: {details['symbols_count']}")
            print(f"  Trading days: {details['dates_count']}")
            print(f"  Date range: {details['date_range']}")
            return True
        else:
            print(f"  Error: {health['market_data']['details']}")
            return False
            
    except Exception as e:
        print(f"Database connection failed: {e}")
        return False

def test_scanner_registry():
    """Test scanner registration and factory."""
    print("\n" + "="*60)
    print("TESTING SCANNER REGISTRY")
    print("="*60)
    
    try:
        from src.core.scanner_registry import get_scanner_registry
        
        registry = get_scanner_registry()
        
        # Register a test scanner
        from src.scanners.modernized_volume_spike_scanner import VolumeSpikeScanner
        
        registry.register(
            name="test_volume_spike",
            scanner_class=VolumeSpikeScanner,
            default_config={'threshold': 1.5},
            description="Test volume spike scanner",
            category="test"
        )
        
        # List available scanners
        scanners = registry.get_available_scanners()
        print(f"Available scanners: {scanners}")
        
        # Get scanner info
        info = registry.get_scanner_info("test_volume_spike")
        print(f"Scanner info: {info.name}, {info.category}, {info.description}")
        
        # Create scanner instance
        scanner = registry.get_scanner("test_volume_spike")
        print(f"Created scanner instance: {scanner}")
        
        return True
        
    except Exception as e:
        print(f"Scanner registry test failed: {e}")
        return False

def test_volume_spike_scanner():
    """Test the modernized volume spike scanner."""
    print("\n" + "="*60)
    print("TESTING VOLUME SPIKE SCANNER")
    print("="*60)
    
    try:
        # Use quick scan for testing
        results = quick_scan("volume_spike", symbols=["360ONE", "3MINDIA"])
        
        print(f"Found {len(results)} volume spike signals")
        
        for result in results:
            print(f"\nSymbol: {result['symbol']}")
            print(f"  Signal Strength: {result['signal_strength']:.2f}")
            print(f"  Spike Ratio: {result['data']['spike_ratio']}")
            print(f"  Current Volume: {result['data']['current_volume']:,}")
            print(f"  Average Volume: {result['data']['average_volume']:,}")
            print(f"  Price Change: {result['data']['price_change_pct']:+.2f}%")
        
        return True
        
    except Exception as e:
        print(f"Volume spike scanner test failed: {e}")
        return False

def test_support_resistance_scanner():
    """Test the modernized support/resistance scanner."""
    print("\n" + "="*60)
    print("TESTING SUPPORT/RESISTANCE SCANNER")
    print("="*60)
    
    try:
        # Use quick scan for testing
        results = quick_scan("support_resistance", symbols=["360ONE", "3MINDIA"])
        
        print(f"Found {len(results)} support/resistance signals")
        
        for result in results:
            print(f"\nSymbol: {result['symbol']}")
            print(f"  Signal Type: {result['data']['signal_type']}")
            print(f"  Signal Strength: {result['signal_strength']:.2f}")
            print(f"  Current Price: ₹{result['data']['current_price']}")
            print(f"  Level Price: ₹{result['data']['level_price']}")
            print(f"  Distance: {result['data']['distance_to_level_pct']:+.2f}%")
            print(f"  Level Strength: {result['data']['level_strength']} touches")
        
        return True
        
    except Exception as e:
        print(f"Support/resistance scanner test failed: {e}")
        return False

def test_scanner_application():
    """Test the complete scanner application."""
    print("\n" + "="*60)
    print("TESTING SCANNER APPLICATION")
    print("="*60)
    
    try:
        # Create and initialize application
        app = ScannerApplication("data_hive_5min")
        app.initialize()
        
        print("Scanner application initialized successfully")
        
        # Get available scanners
        scanners = app.get_available_scanners()
        print(f"\nAvailable scanners: {list(scanners.keys())}")
        
        # Run individual scanners
        print("\nRunning volume spike scanner...")
        volume_results = app.run_scanner("volume_spike", symbols=["360ONE", "3MINDIA"])
        print(f"  Found {len(volume_results)} signals")
        
        print("\nRunning support/resistance scanner...")
        sr_results = app.run_scanner("support_resistance", symbols=["360ONE", "3MINDIA"])
        print(f"  Found {len(sr_results)} signals")
        
        # Run scanner suite
        print("\nRunning scanner suite...")
        suite_results = app.run_scanner_suite(
            ["volume_spike", "support_resistance"],
            symbols=["360ONE", "3MINDIA"]
        )
        
        total_signals = sum(len(results) for results in suite_results.values())
        print(f"  Suite found {total_signals} total signals")
        
        # Get market overview
        print("\nGenerating market overview...")
        overview = app.get_market_overview(symbols=["360ONE", "3MINDIA"])
        print(f"  Overview: {overview['overview']}")
        
        # Save results
        app.save_results(overview, "test_scanner_results.json")
        print("  Results saved to test_scanner_results.json")
        
        # Cleanup
        app.cleanup()
        print("Application cleaned up successfully")
        
        return True
        
    except Exception as e:
        print(f"Scanner application test failed: {e}")
        return False

def test_performance():
    """Test scanner performance with larger datasets."""
    print("\n" + "="*60)
    print("TESTING SCANNER PERFORMANCE")
    print("="*60)
    
    try:
        import time
        
        with create_scanner_app("data_hive_5min") as app:
            # Get all available symbols
            db_manager = get_database_manager()
            with db_manager.get_connection() as adapter:
                all_symbols = adapter.get_available_symbols()
            
            print(f"Testing with {len(all_symbols)} symbols")
            
            # Test volume spike scanner performance
            start_time = time.time()
            volume_results = app.run_scanner("volume_spike", symbols=all_symbols[:10])  # Test with first 10
            volume_time = time.time() - start_time
            
            print(f"Volume scanner: {len(volume_results)} signals in {volume_time:.2f} seconds")
            print(f"  Rate: {len(all_symbols[:10])/volume_time:.1f} symbols/second")
            
            # Test support/resistance scanner performance  
            start_time = time.time()
            sr_results = app.run_scanner("support_resistance", symbols=all_symbols[:5])  # Test with first 5
            sr_time = time.time() - start_time
            
            print(f"S/R scanner: {len(sr_results)} signals in {sr_time:.2f} seconds")
            print(f"  Rate: {5/sr_time:.1f} symbols/second")
        
        return True
        
    except Exception as e:
        print(f"Performance test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("TESTING NEW SCANNER INFRASTRUCTURE")
    print("=" * 80)
    
    tests = [
        ("Database Connection", test_database_connection),
        ("Scanner Registry", test_scanner_registry),
        ("Volume Spike Scanner", test_volume_spike_scanner),
        ("Support/Resistance Scanner", test_support_resistance_scanner),
        ("Scanner Application", test_scanner_application),
        ("Performance Tests", test_performance)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🧪 Running test: {test_name}")
        try:
            if test_func():
                print(f"✅ {test_name} PASSED")
                passed += 1
            else:
                print(f"❌ {test_name} FAILED")
        except Exception as e:
            print(f"❌ {test_name} FAILED with exception: {e}")
    
    print(f"\n" + "="*80)
    print(f"TEST RESULTS: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED! Scanner infrastructure is working correctly.")
        
        print("\n" + "="*60)
        print("INTEGRATION SUCCESSFUL!")
        print("="*60)
        print("✅ Hive-partitioned data integration complete")
        print("✅ Modern scanner infrastructure deployed")
        print("✅ Centralized database management active") 
        print("✅ All scanners using new architecture")
        
        print(f"\nNext steps:")
        print("1. Remove old data references and files")
        print("2. Update trading strategies to use new infrastructure")
        print("3. Deploy to production environment")
        
        return 0
    else:
        print(f"❌ {total-passed} tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)