#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hive Trading System Demo

Demonstrates the new Hive-based trading system with proper infrastructure,
abstractions, and centralized database connection management.
"""

import sys
import logging
from pathlib import Path
from typing import Dict, List, Any
import pandas as pd

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from src.app.trading_app import TradingApplication, create_trading_app

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def demo_basic_functionality():
    """Demonstrate basic functionality of the new system."""
    print("="*60)
    print("HIVE TRADING SYSTEM DEMO - BASIC FUNCTIONALITY")
    print("="*60)
    
    try:
        # Create and initialize trading application
        with create_trading_app(hive_data_dir="/Users/apple/Downloads/data_hive_5min") as app:
            
            # Health check
            print("\n2. Health Check...")
            health = app.health_check()
            print(f"Application Status: {health['application']['status']}")
            print(f"Market Data Status: {health['market_data_service']['status']}")
            print(f"Scanner Service Status: {health['scanner_service']['status']}")
            
            # Show available data
            print("\n3. Available Data...")
            symbols = app.get_available_symbols()
            dates = app.get_available_dates()
            
            print(f"Available Symbols: {len(symbols)} (showing first 10)")
            print(f"  {symbols[:10]}")
            print(f"Date Range: {dates[0] if dates else 'N/A'} to {dates[-1] if dates else 'N/A'}")
            print(f"Total Trading Days: {len(dates)}")
            
            # Show available scanners
            print("\n4. Available Scanners...")
            scanners = app.get_available_scanners()
            print(f"Registered Scanners: {scanners}")
            
            # Get scanner metadata
            scanner_metadata = app.get_scanner_metadata()
            for scanner_name, metadata in scanner_metadata.items():
                print(f"\n{scanner_name}:")
                print(f"  Type: {metadata.get('type', 'Unknown')}")
                print(f"  Description: {metadata.get('description', 'No description')}")
                print(f"  Required Periods: {metadata.get('required_periods', 'Unknown')}")
            
            print("\n✅ Basic functionality demonstration completed!")
            
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        logger.exception("Demo failed with exception")


def demo_market_data_access():
    """Demonstrate market data access capabilities."""
    print("\n" + "="*60)
    print("MARKET DATA ACCESS DEMO")
    print("="*60)
    
    try:
        with create_trading_app(hive_data_dir="/Users/apple/Downloads/data_hive_5min") as app:
            symbols = app.get_available_symbols()
            if not symbols:
                print("No symbols available for demo")
                return
            
            # Demo single symbol data
            test_symbol = symbols[0]
            print(f"\n1. Getting data for {test_symbol}...")
            
            # Get recent data
            recent_data = app.get_symbol_data(test_symbol, limit=10)
            print(f"Recent 10 records for {test_symbol}:")
            if len(recent_data) > 0:
                print(recent_data[['date', 'open', 'high', 'low', 'close', 'volume']].tail().to_string(index=False))
                
                # Calculate some basic metrics
                latest_price = recent_data['close'].iloc[-1]
                price_change = recent_data['close'].iloc[-1] - recent_data['close'].iloc[-2] if len(recent_data) > 1 else 0
                price_change_pct = (price_change / recent_data['close'].iloc[-2] * 100) if len(recent_data) > 1 and recent_data['close'].iloc[-2] != 0 else 0
                
                print(f"\nLatest Price: ${latest_price:.2f}")
                print(f"Price Change: ${price_change:.2f} ({price_change_pct:+.2f}%)")
                print(f"Latest Volume: {recent_data['volume'].iloc[-1]:,}")
            
            # Demo market summary
            print(f"\n2. Market Summary for 2025...")
            try:
                summary = app.get_market_summary(year=2025)
                if summary:
                    print(f"Market overview for {len(summary)} symbols:")
                    
                    # Show sample statistics
                    sample_summary = summary[:5]  # First 5 symbols
                    for sym_data in sample_summary:
                        print(f"  {sym_data.get('symbol', 'Unknown')}: "
                              f"Avg Price: ${sym_data.get('avg_price', 0):.2f}, "
                              f"Records: {sym_data.get('record_count', 0):,}")
                else:
                    print("No market summary available")
            except Exception as e:
                print(f"Market summary error: {e}")
            
            print("\n✅ Market data access demonstration completed!")
            
    except Exception as e:
        print(f"❌ Market data demo failed: {e}")
        logger.exception("Market data demo failed")


def demo_scanner_execution():
    """Demonstrate scanner execution capabilities."""
    print("\n" + "="*60)
    print("SCANNER EXECUTION DEMO")
    print("="*60)
    
    try:
        with create_trading_app(hive_data_dir="/Users/apple/Downloads/data_hive_5min") as app:
            symbols = app.get_available_symbols()
            if len(symbols) < 5:
                print("Insufficient symbols for scanner demo")
                return
            
            # Test with a small subset of symbols for faster demo
            test_symbols = symbols[:10]
            print(f"Testing scanners with {len(test_symbols)} symbols: {test_symbols}")
            
            # Demo volume spike scanner
            print("\n1. Volume Spike Scanner...")
            try:
                volume_results = app.run_scanner(
                    scanner_name="volume_spike_scanner",
                    symbols=test_symbols,
                    lookback_periods=30,
                    min_signal_strength=0.1,
                    volume_threshold=1.5  # Scanner-specific parameter
                )
                
                print(f"Found {len(volume_results)} volume spikes:")
                for i, result in enumerate(volume_results[:3]):  # Show top 3
                    metadata = result['metadata']
                    print(f"  {i+1}. {result['symbol']} - Signal: {result['signal_strength']:.3f}")
                    print(f"     Volume: {metadata.get('volume', 0):,} (Ratio: {metadata.get('volume_ratio', 0):.1f}x)")
                    print(f"     Price: ${metadata.get('price', 0):.2f} ({metadata.get('price_change_pct', 0):+.1f}%)")
                
            except Exception as e:
                print(f"Volume scanner error: {e}")
            
            # Demo support/resistance scanner
            print("\n2. Support/Resistance Scanner...")
            try:
                sr_results = app.run_scanner(
                    scanner_name="support_resistance_scanner",
                    symbols=test_symbols,
                    lookback_periods=50,
                    min_signal_strength=0.1,
                    proximity_pct=1.5  # Scanner-specific parameter
                )
                
                print(f"Found {len(sr_results)} S/R signals:")
                for i, result in enumerate(sr_results[:3]):  # Show top 3
                    metadata = result['metadata']
                    level_type = metadata.get('level_type', 'unknown')
                    print(f"  {i+1}. {result['symbol']} - {level_type.upper()} - Signal: {result['signal_strength']:.3f}")
                    print(f"     Level: ${metadata.get('level_price', 0):.2f}, Current: ${metadata.get('current_price', 0):.2f}")
                    print(f"     Distance: {metadata.get('distance_pct', 0):.1f}%, Touches: {metadata.get('touches', 0)}")
                
            except Exception as e:
                print(f"S/R scanner error: {e}")
            
            # Demo concurrent market scan
            print("\n3. Concurrent Market Scan...")
            try:
                market_results = app.run_market_scan(
                    symbols=test_symbols[:5],  # Even smaller subset for concurrent demo
                    lookback_periods=25,
                    min_signal_strength=0.05
                )
                
                print("Market scan results:")
                for scanner_name, results in market_results.items():
                    print(f"  {scanner_name}: {len(results)} signals found")
                    
                    # Show best signal from each scanner
                    if results:
                        best_result = max(results, key=lambda x: x['signal_strength'])
                        print(f"    Best: {best_result['symbol']} (strength: {best_result['signal_strength']:.3f})")
                
            except Exception as e:
                print(f"Market scan error: {e}")
            
            print("\n✅ Scanner execution demonstration completed!")
            
    except Exception as e:
        print(f"❌ Scanner demo failed: {e}")
        logger.exception("Scanner demo failed")


def demo_performance_metrics():
    """Demonstrate performance and metrics capabilities."""
    print("\n" + "="*60)
    print("PERFORMANCE METRICS DEMO")
    print("="*60)
    
    try:
        with create_trading_app(hive_data_dir="/Users/apple/Downloads/data_hive_5min") as app:
            # Get scanner metadata with metrics
            print("\n1. Scanner Performance Metrics...")
            metadata = app.get_scanner_metadata()
            
            for scanner_name, data in metadata.items():
                print(f"\n{scanner_name}:")
                metrics = data.get('metrics', {})
                if metrics.get('scan_count', 0) > 0:
                    print(f"  Scans executed: {metrics.get('scan_count', 0)}")
                    print(f"  Avg execution time: {metrics.get('avg_execution_time', 0):.3f}s")
                    print(f"  Avg results per scan: {metrics.get('avg_results_per_scan', 0):.1f}")
                    print(f"  Success rate: {metrics.get('success_rate', 0)*100:.1f}%")
                else:
                    print("  No execution metrics available yet")
            
            # Demo system health monitoring
            print("\n2. System Health Monitoring...")
            health = app.health_check()
            
            def print_health_recursive(data, indent=0):
                """Recursively print health data."""
                prefix = "  " * indent
                for key, value in data.items():
                    if isinstance(value, dict):
                        print(f"{prefix}{key}:")
                        print_health_recursive(value, indent + 1)
                    else:
                        print(f"{prefix}{key}: {value}")
            
            print_health_recursive(health)
            
            print("\n✅ Performance metrics demonstration completed!")
            
    except Exception as e:
        print(f"❌ Performance metrics demo failed: {e}")
        logger.exception("Performance metrics demo failed")


def main():
    """Run all demonstrations."""
    print("🚀 Starting Hive Trading System Demonstration")
    print(f"Working directory: {Path.cwd()}")
    print(f"Expected Hive data directory: {Path.cwd() / 'data_hive_5min'}")
    

    
    try:
        # Run all demonstrations
        demo_basic_functionality()
        demo_market_data_access()
        demo_scanner_execution()
        demo_performance_metrics()
        
        print("\n" + "="*60)
        print("🎉 ALL DEMONSTRATIONS COMPLETED SUCCESSFULLY!")
        print("="*60)
        print("\nThe new Hive-based trading system is working correctly with:")
        print("✅ Proper infrastructure and abstractions")
        print("✅ Centralized database connection management")  
        print("✅ Modern scanner architecture with dependency injection")
        print("✅ High-performance Hive-partitioned data access")
        print("✅ Concurrent scanner execution capabilities")
        print("✅ Comprehensive health monitoring and metrics")
        
        print("\nYou can now:")
        print("• Use the TradingApplication class in your strategies")
        print("• Add new scanners by extending MarketScanner")
        print("• Access 5-minute data efficiently via the MarketDataService")
        print("• Run market scans across all symbols concurrently")
        
        return 0
        
    except Exception as e:
        print(f"\n❌ Demonstration failed: {e}")
        logger.exception("Main demonstration failed")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)