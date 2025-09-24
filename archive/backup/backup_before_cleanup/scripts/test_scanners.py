#!/usr/bin/env python3
"""Simple test script to demonstrate scanner functionality."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from scanners.volume_spike_scanner import VolumeSpikeScanner
from scanners.support_resistance_scanner import SupportResistanceScanner

def test_volume_spike_scanner():
    """Test the volume spike scanner."""
    print("🔍 Testing Volume Spike Scanner")
    print("-" * 40)

    scanner = VolumeSpikeScanner()

    # Test with sample symbols
    symbols = ['AXISBANK', 'HDFCBANK']
    threshold = 2.0

    print(f"Scanning symbols: {symbols}")
    print(f"Volume threshold: {threshold}x")

    results = scanner.scan(symbols, threshold)

    for result in results:
        symbol = result['symbol']
        spikes = result['spikes']
        print(f"\n📈 {symbol}: {len(spikes)} volume spikes detected")

        # Show first few spikes
        for i, spike in enumerate(spikes[:3]):
            timestamp = spike['timestamp']
            volume_ratio = spike['volume_ratio']
            volume = spike['volume']
            print(f"  {i+1}. {timestamp}: {volume_ratio:.2f}x ({volume:,} volume)")

    return results

def test_support_resistance_scanner():
    """Test the support/resistance scanner."""
    print("\n🏗️  Testing Support/Resistance Scanner")
    print("-" * 40)

    scanner = SupportResistanceScanner()

    # Test with sample symbols
    symbols = ['AXISBANK', 'HDFCBANK']
    lookback_days = 20

    print(f"Scanning symbols: {symbols}")
    print(f"Lookback period: {lookback_days} days")

    results = scanner.scan(symbols, lookback_days)

    for result in results:
        symbol = result['symbol']
        support_levels = result['support_levels']
        resistance_levels = result['resistance_levels']

        print(f"\n🏗️  {symbol}:")
        print(f"  Support levels: {support_levels}")
        print(f"  Resistance levels: {resistance_levels}")

    return results

def main():
    """Main test function."""
    print("🚀 AlgoTrading Scanner Test")
    print("=" * 50)

    try:
        # Test volume spike scanner
        volume_results = test_volume_spike_scanner()

        # Test support/resistance scanner
        sr_results = test_support_resistance_scanner()

        print("\n✅ Scanner tests completed successfully!")

        # Summary
        total_volume_spikes = sum(len(result['spikes']) for result in volume_results)
        total_sr_levels = sum(len(result['support_levels']) + len(result['resistance_levels']) for result in sr_results)

        print("\n📊 Summary:")
        print(f"  Volume spikes detected: {total_volume_spikes}")
        print(f"  Support/Resistance levels detected: {total_sr_levels}")

    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0

if __name__ == '__main__':
    exit(main())
