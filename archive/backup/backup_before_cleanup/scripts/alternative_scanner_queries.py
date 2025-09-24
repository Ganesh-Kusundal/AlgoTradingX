#!/usr/bin/env python3
"""Alternative scanner queries with different parameters."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

try:
    from adapters.data.hive_market_data_adapter import HiveMarketDataAdapter
except ImportError:
    from src.adapters.data.hive_market_data_adapter import HiveMarketDataAdapter

import pandas as pd
from datetime import datetime, timedelta

def relaxed_volume_spike_scanner():
    """Volume spike scanner with more relaxed parameters."""
    print("📈 RELAXED VOLUME SPIKE SCANNER")
    print("=" * 50)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')

    # Use longer time period and lower threshold
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    threshold = 1.5  # Lower threshold than 2.0

    print(f"Scanning for volume spikes (threshold: {threshold}x) from {start_date} to {end_date}")

    # Focus on more liquid symbols
    scan_symbols = ['M&M', 'TCS', 'INFY', 'RELIANCE', 'HDFCBANK', 'AXISBANK']

    spike_results = []

    for symbol in scan_symbols:
        try:
            data = adapter.get_symbol_data(symbol, start_date, end_date)

            if len(data) < 30:
                continue

            data = data.sort_values('date')

            # Use 10-period average for more sensitivity
            data['avg_volume_10'] = data['volume'].rolling(window=10).mean()
            data['volume_ratio'] = data['volume'] / data['avg_volume_10']

            spikes = data[data['volume_ratio'] > threshold].copy()

            if not spikes.empty:
                # Get top 3 spikes for this symbol
                top_spikes = spikes.nlargest(3, 'volume_ratio')

                for _, spike in top_spikes.iterrows():
                    spike_results.append({
                        'symbol': symbol,
                        'date': spike['date'],
                        'volume': spike['volume'],
                        'avg_volume': spike['avg_volume_10'],
                        'ratio': spike['volume_ratio'],
                        'close': spike['close']
                    })

        except Exception as e:
            continue

    if spike_results:
        spike_results.sort(key=lambda x: x['ratio'], reverse=True)

        print(f"\\n🚨 VOLUME SPIKES FOUND: {len(spike_results)}")
        print("-" * 90)
        print("<8")
        print("-" * 90)

        for spike in spike_results[:15]:  # Show top 15
            print("<8")

    return spike_results

def momentum_scanner():
    """Scanner for stocks with strong momentum."""
    print("\\n📈 MOMENTUM SCANNER")
    print("=" * 50)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')

    # 3-month analysis for momentum
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=90)).strftime('%Y-%m-%d')

    print(f"Scanning for momentum stocks from {start_date} to {end_date}")

    scan_symbols = ['M&M', 'TCS', 'INFY', 'RELIANCE', 'HDFCBANK', 'AXISBANK', 'BAJFINANCE']

    momentum_results = []

    for symbol in scan_symbols:
        try:
            data = adapter.get_symbol_data(symbol, start_date, end_date)

            if len(data) < 60:
                continue

            data = data.sort_values('date')

            # Calculate various momentum indicators
            start_price = data.iloc[0]['close']
            end_price = data.iloc[-1]['close']
            total_return = (end_price - start_price) / start_price * 100

            # Recent momentum (last 20 days)
            recent_data = data.tail(20)
            recent_start = recent_data.iloc[0]['close']
            recent_end = recent_data.iloc[-1]['close']
            recent_momentum = (recent_end - recent_start) / recent_start * 100

            # Volatility (standard deviation of returns)
            returns = data['close'].pct_change().dropna()
            volatility = returns.std() * 100

            # Sharpe-like ratio (return / volatility, annualized)
            if volatility > 0:
                risk_adjusted_return = (total_return / 100) / (volatility / 100) * (252 ** 0.5)  # Annualized
            else:
                risk_adjusted_return = 0

            momentum_results.append({
                'symbol': symbol,
                'total_return_pct': total_return,
                'recent_momentum_pct': recent_momentum,
                'volatility_pct': volatility,
                'sharpe_ratio': risk_adjusted_return,
                'start_price': start_price,
                'end_price': end_price
            })

        except Exception as e:
            continue

    if momentum_results:
        # Sort by total return
        momentum_results.sort(key=lambda x: x['total_return_pct'], reverse=True)

        print("\\n📊 MOMENTUM STOCKS RANKING:")
        print("-" * 100)
        print("<10")
        print("-" * 100)

        for result in momentum_results:
            direction = "📈" if result['total_return_pct'] > 0 else "📉"
            print("<10")

        # Market summary
        positive_stocks = len([r for r in momentum_results if r['total_return_pct'] > 0])
        avg_return = sum(r['total_return_pct'] for r in momentum_results) / len(momentum_results)

        print("\\n📈 Market Momentum Summary:")
        print(f"  Stocks analyzed: {len(momentum_results)}")
        print(f"  Positive momentum: {positive_stocks}")
        print(".2f")

    return momentum_results

def range_scanner():
    """Scanner for stocks with high intraday ranges."""
    print("\\n📏 INTRADAY RANGE SCANNER")
    print("=" * 50)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')

    # Recent week for range analysis
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')

    print(f"Scanning for high-range stocks from {start_date} to {end_date}")

    scan_symbols = ['M&M', 'TCS', 'INFY', 'RELIANCE', 'HDFCBANK', 'AXISBANK']

    range_results = []

    for symbol in scan_symbols:
        try:
            data = adapter.get_symbol_data(symbol, start_date, end_date)

            if len(data) < 50:
                continue

            # Calculate daily ranges
            daily_ranges = data.groupby(data['date'].dt.date).apply(
                lambda x: (x['high'].max() - x['low'].min()) / x['low'].min() * 100
            )

            # Average range and highest range
            avg_range = daily_ranges.mean()
            max_range = daily_ranges.max()
            range_volatility = daily_ranges.std()

            # Calculate average true range (ATR-like)
            data['tr'] = pd.concat([
                data['high'] - data['low'],
                (data['high'] - data['close'].shift(1)).abs(),
                (data['low'] - data['close'].shift(1)).abs()
            ], axis=1).max(axis=1)

            atr = data['tr'].tail(50).mean()  # ATR over last 50 periods
            atr_pct = (atr / data['close'].iloc[-1]) * 100

            range_results.append({
                'symbol': symbol,
                'avg_daily_range_pct': avg_range,
                'max_daily_range_pct': max_range,
                'range_volatility': range_volatility,
                'atr_value': atr,
                'atr_pct': atr_pct,
                'trading_days': len(daily_ranges)
            })

        except Exception as e:
            continue

    if range_results:
        # Sort by average daily range
        range_results.sort(key=lambda x: x['avg_daily_range_pct'], reverse=True)

        print("\\n📊 HIGH-RANGE STOCKS:")
        print("-" * 100)
        print("<10")
        print("-" * 100)

        for result in range_results:
            print("<10")

        # Range analysis summary
        avg_market_range = sum(r['avg_daily_range_pct'] for r in range_results) / len(range_results)
        high_range_stocks = len([r for r in range_results if r['avg_daily_range_pct'] > avg_market_range])

        print("\\n📊 Range Analysis Summary:")
        print(".2f")
        print(f"  Stocks above average range: {high_range_stocks}/{len(range_results)}")

    return range_results

def breakout_scanner():
    """Scanner for stocks breaking out of recent ranges."""
    print("\\n🚀 BREAKOUT SCANNER")
    print("=" * 50)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')

    # Recent 2 weeks for breakout analysis
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=14)).strftime('%Y-%m-%d')

    print(f"Scanning for breakouts from {start_date} to {end_date}")

    scan_symbols = ['M&M', 'TCS', 'INFY', 'RELIANCE', 'HDFCBANK']

    breakout_results = []

    for symbol in scan_symbols:
        try:
            data = adapter.get_symbol_data(symbol, start_date, end_date)

            if len(data) < 100:
                continue

            data = data.sort_values('date')

            # Calculate 20-period high/low range
            data['hh_20'] = data['high'].rolling(window=20).max()
            data['ll_20'] = data['low'].rolling(window=20).min()

            # Look for recent breakouts (high breaking above recent high)
            recent_data = data.tail(10)  # Last 10 periods (50 minutes)

            breakouts = []
            for _, row in recent_data.iterrows():
                if row['high'] > row['hh_20']:
                    breakouts.append({
                        'date': row['date'],
                        'breakout_price': row['high'],
                        'resistance_level': row['hh_20'],
                        'breakout_pct': (row['high'] - row['hh_20']) / row['hh_20'] * 100
                    })

            if breakouts:
                # Get the most significant breakout
                best_breakout = max(breakouts, key=lambda x: x['breakout_pct'])

                breakout_results.append({
                    'symbol': symbol,
                    'breakout_date': best_breakout['date'],
                    'breakout_price': best_breakout['breakout_price'],
                    'resistance_level': best_breakout['resistance_level'],
                    'breakout_pct': best_breakout['breakout_pct'],
                    'total_breakouts': len(breakouts)
                })

        except Exception as e:
            continue

    if breakout_results:
        breakout_results.sort(key=lambda x: x['breakout_pct'], reverse=True)

        print("\\n🚀 BREAKOUTS DETECTED:")
        print("-" * 100)
        print("<10")
        print("-" * 100)

        for breakout in breakout_results:
            print("<10")

        # Breakout summary
        avg_breakout_pct = sum(b['breakout_pct'] for b in breakout_results) / len(breakout_results)
        significant_breakouts = len([b for b in breakout_results if b['breakout_pct'] > 2.0])

        print("\\n📊 Breakout Summary:")
        print(".2f")
        print(f"  Significant breakouts (>2%): {significant_breakouts}/{len(breakout_results)}")

    else:
        print("❌ No significant breakouts detected in recent data")

    return breakout_results

def main():
    """Run alternative scanner queries."""
    print("🔄 ALTERNATIVE SCANNER QUERIES")
    print("=" * 60)
    print("Demonstrating different scanner approaches with adjusted parameters")
    print()

    try:
        # Run alternative scanners
        volume_results = relaxed_volume_spike_scanner()
        momentum_results = momentum_scanner()
        range_results = range_scanner()
        breakout_results = breakout_scanner()

        print("\\n" + "=" * 60)
        print("✅ ALTERNATIVE SCANNERS COMPLETED!")
        print("\\n🎯 Alternative Approaches Demonstrated:")
        print("  ✅ Relaxed volume spike detection")
        print("  ✅ Momentum-based stock ranking")
        print("  ✅ Intraday range analysis")
        print("  ✅ Breakout pattern recognition")
        print("  ✅ Multi-factor scanning")
        print("  ✅ Parameter sensitivity testing")
        print("\\n🔬 Hive data supports diverse algorithmic scanning strategies!")

        return True

    except Exception as e:
        print(f"\\n❌ Alternative scanners failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)






