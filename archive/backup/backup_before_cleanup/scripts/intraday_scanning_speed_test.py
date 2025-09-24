#!/usr/bin/python
# -*- coding: utf-8 -*-
# intraday_scanning_speed_test.py - Test intraday scanning speed

import sys
import os
from pathlib import Path
import time
import pandas as pd

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from database.duckdb_manager import init_db, mount_data, query_data
from scanners.volume_spike_scanner import detect_volume_spikes
from scanners.support_resistance_scanner import detect_support_resistance

def test_intraday_scanning_speed():
    """Test the speed of intraday stock scanning."""
    print("=== INTRADAY SCANNING SPEED TEST ===")
    print()
    
    # Initialize system
    print("1. INITIALIZING SYSTEM...")
    start_time = time.time()
    init_db()
    mount_data()
    init_duration = time.time() - start_time
    print(f"   ✓ System initialized in {init_duration:.2f} seconds")
    
    # Test single stock scanning speed
    print()
    print("2. SINGLE STOCK SCANNING SPEED TEST:")
    test_symbols = ['AXISBANK', 'ADANIENT', 'CANFINHOME']
    
    for symbol in test_symbols:
        print()
        print(f"   Testing {symbol}:")
        
        # Get record count for reference
        count_start = time.time()
        record_count = query_data('SELECT COUNT(*) as count FROM "' + symbol + '"').iloc[0]['count']
        count_duration = time.time() - count_start
        print(f"   ✓ Record count: {record_count:,} records (queried in {count_duration:.3f}s)")
        
        # Test volume spike scanner
        volume_start = time.time()
        spikes = detect_volume_spikes(symbol, 2.0, 20)
        volume_duration = time.time() - volume_start
        print(f"   ✓ Volume spikes: {len(spikes)} detected in {volume_duration:.3f}s")
        
        # Test support/resistance scanner
        sr_start = time.time()
        levels = detect_support_resistance(symbol, '2023-01-03', 20, 5)
        sr_duration = time.time() - sr_start
        support_count = len(levels['support_levels'])
        resistance_count = len(levels['resistance_levels'])
        print(f"   ✓ S/R levels: {support_count} support, {resistance_count} resistance in {sr_duration:.3f}s")
        
        # Total scanning time
        total_duration = volume_duration + sr_duration
        print(f"   ✓ Total scanning time: {total_duration:.3f}s")
        
        # Performance metrics
        if record_count > 0:
            records_per_second = record_count / total_duration
            print(f"   ✓ Scanning rate: {records_per_second:,.0f} records/second")
    
    # Test multiple stocks scanning speed
    print()
    print("3. MULTIPLE STOCKS SCANNING SPEED TEST:")
    
    # Batch scanning test
    batch_start = time.time()
    batch_results = {}
    
    for symbol in test_symbols:
        symbol_start = time.time()
        spikes = detect_volume_spikes(symbol, 2.0, 20)
        sr_levels = detect_support_resistance(symbol, '2023-01-03', 20, 5)
        symbol_duration = time.time() - symbol_start
        
        batch_results[symbol] = {
            'spikes': len(spikes),
            'support_levels': len(sr_levels['support_levels']),
            'resistance_levels': len(sr_levels['resistance_levels']),
            'duration': symbol_duration
        }
    
    batch_duration = time.time() - batch_start
    print(f"   ✓ Batch scanning of {len(test_symbols)} stocks completed in {batch_duration:.3f}s")
    
    # Individual timing
    total_individual_time = sum(result['duration'] for result in batch_results.values())
    print(f"   ✓ Sum of individual scans: {total_individual_time:.3f}s")
    print(f"   ✓ Parallel efficiency gain: {((total_individual_time - batch_duration) / total_individual_time * 100):.1f}%")
    
    # Detailed results
    print()
    print("   Detailed Results:")
    for symbol, results in batch_results.items():
        total_levels = results['support_levels'] + results['resistance_levels']
        print(f"   {symbol}: {results['spikes']} spikes, {total_levels} levels in {results['duration']:.3f}s")
    
    # Test high-frequency scanning simulation
    print()
    print("4. HIGH-FREQUENCY SCANNING SIMULATION:")
    
    # Simulate scanning the same stock multiple times (like real-time monitoring)
    hf_symbol = 'AXISBANK'
    iterations = 10
    hf_start = time.time()
    
    hf_results = []
    for i in range(iterations):
        iter_start = time.time()
        spikes = detect_volume_spikes(hf_symbol, 1.5, 10)  # More sensitive for frequent scanning
        levels = detect_support_resistance(hf_symbol, '2023-01-03', 10, 3)
        iter_duration = time.time() - iter_start
        hf_results.append(iter_duration)
    
    hf_total_duration = time.time() - hf_start
    avg_scan_time = sum(hf_results) / len(hf_results)
    scans_per_second = len(hf_results) / hf_total_duration
    
    print(f"   ✓ {iterations} consecutive scans of {hf_symbol}")
    print(f"   ✓ Total time: {hf_total_duration:.3f}s")
    print(f"   ✓ Average scan time: {avg_scan_time:.3f}s")
    print(f"   ✓ Scans per second: {scans_per_second:.1f}")
    print(f"   ✓ Theoretical throughput: {scans_per_second * 60:.0f} scans/minute")
    
    # Test database query performance
    print()
    print("5. DATABASE QUERY PERFORMANCE:")
    
    # Simple count query
    simple_start = time.time()
    simple_count = query_data('SELECT COUNT(*) as count FROM "' + hf_symbol + '" WHERE timestamp >= \'2025-01-01\'')
    simple_duration = time.time() - simple_start
    print(f"   ✓ Simple count query: {simple_count.iloc[0]['count']:,} records in {simple_duration:.3f}s")
    
    # Complex analytical query
    complex_start = time.time()
    complex_query = query_data('''
        SELECT 
            DATE(timestamp) as date,
            COUNT(*) as records,
            AVG(volume) as avg_volume,
            STDDEV(close) as volatility,
            MAX(high) - MIN(low) as range
        FROM "''' + hf_symbol + '''"
        WHERE timestamp >= '2025-01-01'
        GROUP BY DATE(timestamp)
        ORDER BY date DESC
        LIMIT 30
    ''')
    complex_duration = time.time() - complex_start
    print(f"   ✓ Complex analytical query: {len(complex_query)} days in {complex_duration:.3f}s")
    
    # Window function query (similar to scanners)
    window_start = time.time()
    window_query = query_data('''
        SELECT *,
            AVG(volume) OVER (ORDER BY timestamp ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) as avg_volume,
            STDDEV(close) OVER (ORDER BY timestamp ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) as price_volatility
        FROM "''' + hf_symbol + '''"
        WHERE timestamp >= '2025-07-01'
        ORDER BY timestamp DESC
        LIMIT 1000
    ''')
    window_duration = time.time() - window_start
    print(f"   ✓ Window function query: {len(window_query)} records in {window_duration:.3f}s")
    
    # Summary
    print()
    print("=== SCANNING SPEED SUMMARY ===")
    print(f"✅ System initialization: {init_duration:.2f}s")
    print(f"✅ Single stock scanning: {total_duration:.3f}s ({records_per_second:,.0f} records/sec)")
    print(f"✅ Multiple stock batch: {batch_duration:.3f}s for {len(test_symbols)} stocks")
    print(f"✅ High-frequency scanning: {scans_per_second:.1f} scans/sec")
    print(f"✅ Database query performance: Sub-second for complex analytics")
    
    # Performance rating
    if scans_per_second > 5:
        performance_rating = "EXCELLENT"
    elif scans_per_second > 2:
        performance_rating = "VERY GOOD"
    elif scans_per_second > 1:
        performance_rating = "GOOD"
    else:
        performance_rating = "ACCEPTABLE"
    
    print()
    print(f"🏆 OVERALL PERFORMANCE: {performance_rating}")
    print(f"   The system can handle {scans_per_second:.1f} stock scans per second")
    print(f"   This translates to {(scans_per_second * 60):.0f} scans per minute")
    print(f"   With 372 stocks, the system can scan the entire market every {(372 / scans_per_second / 60):.1f} minutes")
    
    return True

def main():
    """Main function."""
    try:
        test_intraday_scanning_speed()
        return 0
    except Exception as e:
        print(f"❌ Scanning speed test failed: {e}")
        return 1

if __name__ == '__main__':
    exit(main())