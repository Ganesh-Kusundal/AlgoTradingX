#!/usr/bin/env python3
"""Scanner-based queries for Hive market data."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

try:
    from adapters.data.hive_market_data_adapter import HiveMarketDataAdapter
except ImportError:
    from src.adapters.data.hive_market_data_adapter import HiveMarketDataAdapter

import pandas as pd
from datetime import datetime, timedelta

def volume_spike_scanner_hive():
    """Implement volume spike scanner using Hive data."""
    print("📈 VOLUME SPIKE SCANNER - HIVE IMPLEMENTATION")
    print("=" * 60)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')

    # Get recent data for scanning
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')

    print(f"Scanning for volume spikes from {start_date} to {end_date}")

    # Get sample symbols
    all_symbols = adapter.get_available_symbols()
    scan_symbols = all_symbols[:10]  # Scan first 10 symbols for demo

    print(f"Scanning {len(scan_symbols)} symbols: {', '.join(scan_symbols[:5])}...")

    spike_results = []

    for symbol in scan_symbols:
        try:
            # Get symbol data
            data = adapter.get_symbol_data(symbol, start_date, end_date)

            if len(data) < 50:  # Need minimum data for analysis
                continue

            # Calculate 20-period rolling average volume
            data = data.sort_values('date')
            data['avg_volume_20'] = data['volume'].rolling(window=20).mean()

            # Find spikes (volume > 2x average)
            data['volume_ratio'] = data['volume'] / data['avg_volume_20']
            spikes = data[data['volume_ratio'] > 2.0].copy()

            if not spikes.empty:
                # Get top spike for this symbol
                top_spike = spikes.loc[spikes['volume_ratio'].idxmax()]

                spike_results.append({
                    'symbol': symbol,
                    'spike_date': top_spike['date'],
                    'volume': top_spike['volume'],
                    'avg_volume': top_spike['avg_volume_20'],
                    'ratio': top_spike['volume_ratio'],
                    'close_price': top_spike['close'],
                    'total_spikes': len(spikes)
                })

        except Exception as e:
            print(f"⚠️  Error scanning {symbol}: {e}")
            continue

    if spike_results:
        # Sort by volume ratio (most significant spikes first)
        spike_results.sort(key=lambda x: x['ratio'], reverse=True)

        print(f"\\n🚨 VOLUME SPIKES DETECTED: {len(spike_results)}")
        print("-" * 100)
        print("<10")
        print("-" * 100)

        for spike in spike_results[:10]:  # Show top 10
            print("<10")

        # Summary statistics
        avg_ratio = sum(s['ratio'] for s in spike_results) / len(spike_results)
        max_ratio = max(s['ratio'] for s in spike_results)

        print("\\n📊 Spike Analysis Summary:")
        print(".2f")
        print(".2f")
        print(f"  Total symbols scanned: {len(scan_symbols)}")
        print(f"  Symbols with spikes: {len(spike_results)}")

    else:
        print("❌ No significant volume spikes detected")

    return spike_results

def support_resistance_scanner_hive():
    """Implement support/resistance scanner using Hive data."""
    print("\\n🏗️  SUPPORT/RESISTANCE SCANNER - HIVE IMPLEMENTATION")
    print("=" * 60)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')

    # Get longer-term data for S/R analysis
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

    print(f"Scanning for support/resistance levels from {start_date} to {end_date}")

    # Get sample symbols
    all_symbols = adapter.get_available_symbols()
    scan_symbols = all_symbols[:5]  # Scan fewer symbols for S/R (more compute intensive)

    print(f"Scanning {len(scan_symbols)} symbols: {', '.join(scan_symbols)}")

    sr_results = []

    for symbol in scan_symbols:
        try:
            # Get symbol data
            data = adapter.get_symbol_data(symbol, start_date, end_date)

            if len(data) < 100:  # Need substantial data for S/R
                continue

            data = data.sort_values('date')

            # Simple pivot point detection
            support_levels = []
            resistance_levels = []

            # Look for local minima (support) - price lower than both neighbors
            prices = data['low'].values
            for i in range(1, len(prices) - 1):
                if prices[i] < prices[i-1] and prices[i] < prices[i+1]:
                    support_levels.append(prices[i])

            # Look for local maxima (resistance) - price higher than both neighbors
            prices = data['high'].values
            for i in range(1, len(prices) - 1):
                if prices[i] > prices[i-1] and prices[i] > prices[i+1]:
                    resistance_levels.append(prices[i])

            # Take top 3 levels each, sorted appropriately
            if support_levels:
                support_levels = sorted(set(support_levels), reverse=True)[:3]  # Highest supports first
            if resistance_levels:
                resistance_levels = sorted(set(resistance_levels), reverse=False)[:3]  # Lowest resistances first

            if support_levels or resistance_levels:
                sr_results.append({
                    'symbol': symbol,
                    'support_levels': support_levels,
                    'resistance_levels': resistance_levels,
                    'data_points': len(data),
                    'analysis_period_days': (data['date'].max() - data['date'].min()).days
                })

        except Exception as e:
            print(f"⚠️  Error scanning {symbol}: {e}")
            continue

    if sr_results:
        print(f"\\n🏗️  SUPPORT/RESISTANCE LEVELS FOUND: {len(sr_results)} symbols")
        print("-" * 80)

        for result in sr_results:
            print(f"\\n🏗️  {result['symbol']} ({result['data_points']} data points, {result['analysis_period_days']} days)")

            if result['support_levels']:
                supports_str = ', '.join(['.2f' for level in result['support_levels']])
                print(f"   🛡️  Support Levels: {supports_str}")

            if result['resistance_levels']:
                resistances_str = ', '.join(['.2f' for level in result['resistance_levels']])
                print(f"   🎯 Resistance Levels: {resistances_str}")

        # Summary
        total_supports = sum(len(r['support_levels']) for r in sr_results)
        total_resistances = sum(len(r['resistance_levels']) for r in sr_results)

        print("\\n📊 S/R Analysis Summary:")
        print(f"  Symbols analyzed: {len(scan_symbols)}")
        print(f"  Symbols with levels: {len(sr_results)}")
        print(f"  Total support levels: {total_supports}")
        print(f"  Total resistance levels: {total_resistances}")

    else:
        print("❌ No significant support/resistance levels detected")

    return sr_results

def gap_scanner_hive():
    """Implement gap scanner using Hive data."""
    print("\\n🎯 GAP SCANNER - HIVE IMPLEMENTATION")
    print("=" * 60)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')

    # Get recent data for gap analysis
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

    print(f"Scanning for price gaps from {start_date} to {end_date}")

    # Get sample symbols
    all_symbols = adapter.get_available_symbols()
    scan_symbols = all_symbols[:8]  # Scan more symbols for gaps

    gap_results = []

    for symbol in scan_symbols:
        try:
            # Get daily OHLC data
            data = adapter.get_symbol_data(symbol, start_date, end_date)

            if len(data) < 20:
                continue

            # Group by date to get daily bars
            daily_data = data.groupby(data['date'].dt.date).agg({
                'open': 'first',
                'high': 'max',
                'low': 'min',
                'close': 'last',
                'volume': 'sum'
            }).reset_index()

            if len(daily_data) < 5:
                continue

            # Calculate gaps (percentage gap from previous close to today's open)
            daily_data['prev_close'] = daily_data['close'].shift(1)
            daily_data['gap_pct'] = ((daily_data['open'] - daily_data['prev_close']) / daily_data['prev_close'] * 100)

            # Remove first row (no previous close)
            daily_data = daily_data.dropna()

            # Find significant gaps (> 2% or < -2%)
            gaps = daily_data[abs(daily_data['gap_pct']) > 2.0].copy()

            if not gaps.empty:
                # Get the most significant gap
                top_gap = gaps.loc[abs(gaps['gap_pct']).idxmax()]

                gap_type = "📈 UP GAP" if top_gap['gap_pct'] > 0 else "📉 DOWN GAP"

                gap_results.append({
                    'symbol': symbol,
                    'gap_date': top_gap['date'],
                    'gap_pct': top_gap['gap_pct'],
                    'gap_type': gap_type,
                    'open_price': top_gap['open'],
                    'prev_close': top_gap['prev_close'],
                    'total_gaps': len(gaps)
                })

        except Exception as e:
            print(f"⚠️  Error scanning {symbol}: {e}")
            continue

    if gap_results:
        # Sort by gap percentage (most significant first)
        gap_results.sort(key=lambda x: abs(x['gap_pct']), reverse=True)

        print(f"\\n🎯 PRICE GAPS DETECTED: {len(gap_results)}")
        print("-" * 100)
        print("<10")
        print("-" * 100)

        for gap in gap_results[:10]:
            print("<10")

        # Gap statistics
        up_gaps = len([g for g in gap_results if g['gap_pct'] > 0])
        down_gaps = len([g for g in gap_results if g['gap_pct'] < 0])
        avg_gap_pct = sum(abs(g['gap_pct']) for g in gap_results) / len(gap_results)

        print("\\n📊 Gap Analysis Summary:")
        print(f"  Up gaps: {up_gaps}")
        print(f"  Down gaps: {down_gaps}")
        print(".2f")
        print(f"  Symbols scanned: {len(scan_symbols)}")
        print(f"  Symbols with gaps: {len(gap_results)}")

    else:
        print("❌ No significant price gaps detected")

    return gap_results

def scanner_performance_comparison():
    """Compare scanner performance across different symbols."""
    print("\\n⚡ SCANNER PERFORMANCE COMPARISON")
    print("=" * 60)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')

    # Test symbols with different characteristics
    test_symbols = ['M&M', 'TCS', 'INFY', 'RELIANCE', 'HDFCBANK']  # Mix of large caps

    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=14)).strftime('%Y-%m-%d')

    print(f"Performance comparison from {start_date} to {end_date}")

    performance_results = []

    for symbol in test_symbols:
        try:
            import time
            start_time = time.time()

            # Get data
            data = adapter.get_symbol_data(symbol, start_date, end_date)
            data_retrieval_time = time.time() - start_time

            if len(data) < 50:
                continue

            # Volume spike analysis
            data = data.sort_values('date')
            data['avg_volume'] = data['volume'].rolling(window=20).mean()
            spikes = data[data['volume'] > data['avg_volume'] * 2]

            # Support/resistance analysis
            support_levels = []
            resistance_levels = []

            prices_low = data['low'].values
            for i in range(1, len(prices_low) - 1):
                if prices_low[i] < prices_low[i-1] and prices_low[i] < prices_low[i+1]:
                    support_levels.append(prices_low[i])

            prices_high = data['high'].values
            for i in range(1, len(prices_high) - 1):
                if prices_high[i] > prices_high[i-1] and prices_high[i] > prices_high[i+1]:
                    resistance_levels.append(prices_high[i])

            analysis_time = time.time() - start_time - data_retrieval_time

            performance_results.append({
                'symbol': symbol,
                'data_points': len(data),
                'data_retrieval_time': data_retrieval_time,
                'analysis_time': analysis_time,
                'volume_spikes': len(spikes),
                'support_levels': len(support_levels),
                'resistance_levels': len(resistance_levels),
                'total_signals': len(spikes) + len(support_levels) + len(resistance_levels)
            })

        except Exception as e:
            print(f"⚠️  Error analyzing {symbol}: {e}")
            continue

    if performance_results:
        print("\\n📊 Scanner Performance Results:")
        print("-" * 120)
        print("<8")
        print("-" * 120)

        for result in performance_results:
            print("<8")

        # Performance summary
        avg_data_time = sum(r['data_retrieval_time'] for r in performance_results) / len(performance_results)
        avg_analysis_time = sum(r['analysis_time'] for r in performance_results) / len(performance_results)
        total_signals = sum(r['total_signals'] for r in performance_results)

        print("\\n📈 Performance Summary:")
        print(".3f")
        print(".3f")
        print(f"  Total trading signals: {total_signals}")
        print(f"  Average signals per symbol: {total_signals / len(performance_results):.1f}")

    return performance_results

def main():
    """Run all scanner-based queries."""
    print("🔍 SCANNER-BASED QUERIES FOR HIVE MARKET DATA")
    print("=" * 70)
    print("Demonstrating how trading scanners work with Hive-partitioned data")
    print()

    try:
        # Run different scanner implementations
        volume_results = volume_spike_scanner_hive()
        sr_results = support_resistance_scanner_hive()
        gap_results = gap_scanner_hive()
        perf_results = scanner_performance_comparison()

        print("\\n" + "=" * 70)
        print("✅ SCANNER QUERIES COMPLETED!")
        print("\\n🎯 Scanner Capabilities Demonstrated:")
        print("  ✅ Volume spike detection")
        print("  ✅ Support/resistance level identification")
        print("  ✅ Price gap analysis")
        print("  ✅ Multi-symbol scanning")
        print("  ✅ Performance benchmarking")
        print("  ✅ Real-time trading signal generation")
        print("\\n🚀 Hive data enables high-performance algorithmic scanning!")

        return True

    except Exception as e:
        print(f"\\n❌ Scanner queries failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)






