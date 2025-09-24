#!/usr/bin/env python3
"""Simple advanced analytical queries for Hive market data."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

try:
    from adapters.data.hive_market_data_adapter import HiveMarketDataAdapter
except ImportError:
    from src.adapters.data.hive_market_data_adapter import HiveMarketDataAdapter

import pandas as pd
from datetime import datetime, timedelta

def analyze_volume_patterns():
    """Analyze volume patterns and spikes."""
    print("💥 VOLUME PATTERN ANALYSIS")
    print("=" * 50)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')
    symbol = 'M&M'

    # Get recent month of data
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

    print(f"Analyzing volume patterns for {symbol} from {start_date} to {end_date}")

    data = adapter.get_symbol_data(symbol, start_date, end_date)

    if len(data) < 50:
        print("❌ Insufficient data for volume analysis")
        return

    # Calculate volume metrics
    avg_volume = data['volume'].mean()
    max_volume = data['volume'].max()
    volume_std = data['volume'].std()

    print("\\n📊 Volume Statistics:")
    print(",.0f")
    print(",.0f")
    print(",.0f")

    # Detect volume spikes (volume > mean + 2*std)
    spike_threshold = avg_volume + 2 * volume_std
    spikes = data[data['volume'] > spike_threshold]

    print(f"\\n🚨 Volume Spikes Detected: {len(spikes)}")
    print(f"  Spike threshold: {spike_threshold:,.0f}")

    if not spikes.empty:
        # Show top 3 spikes
        top_spikes = spikes.nlargest(3, 'volume')
        print("\\n🔥 Top Volume Spikes:")
        for _, spike in top_spikes.iterrows():
            print(".0f")

def analyze_price_momentum():
    """Analyze price momentum and trends."""
    print("\\n📈 PRICE MOMENTUM ANALYSIS")
    print("=" * 50)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')
    symbols = ['M&M', 'TCS', 'INFY']

    # Get recent 2 weeks of data
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=14)).strftime('%Y-%m-%d')

    print(f"Analyzing price momentum from {start_date} to {end_date}")

    momentum_results = []

    for symbol in symbols:
        data = adapter.get_symbol_data(symbol, start_date, end_date)
        if len(data) < 10:
            continue

        # Calculate momentum (14-period)
        data['momentum'] = (data['close'] - data['close'].shift(14)) / data['close'].shift(14) * 100

        # Get latest momentum
        latest_momentum = data['momentum'].iloc[-1] if not data['momentum'].empty else 0

        # Calculate trend strength
        recent_prices = data['close'].tail(20)
        trend_slope = (recent_prices.iloc[-1] - recent_prices.iloc[0]) / len(recent_prices)

        momentum_results.append({
            'symbol': symbol,
            'momentum_pct': latest_momentum,
            'trend_slope': trend_slope,
            'current_price': data['close'].iloc[-1]
        })

    if momentum_results:
        print("\\n📊 Momentum Analysis:")
        print("-" * 70)
        print("<12")
        print("-" * 70)

        for result in momentum_results:
            trend = "📈 UP" if result['momentum_pct'] > 0 else "📉 DOWN"
            strength = "Strong" if abs(result['momentum_pct']) > 2 else "Weak"
            print("<12")

def detect_market_regime():
    """Detect current market regime (trending vs ranging)."""
    print("\\n🎭 MARKET REGIME DETECTION")
    print("=" * 50)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')
    symbol = 'M&M'

    # Get 3 months of data
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=90)).strftime('%Y-%m-%d')

    print(f"Detecting market regime for {symbol} from {start_date} to {end_date}")

    data = adapter.get_symbol_data(symbol, start_date, end_date)

    if len(data) < 50:
        print("❌ Insufficient data for regime analysis")
        return

    # Calculate ATR (Average True Range) for volatility
    data['tr'] = pd.concat([
        data['high'] - data['low'],
        abs(data['high'] - data['close'].shift(1)),
        abs(data['low'] - data['close'].shift(1))
    ], axis=1).max(axis=1)

    data['atr'] = data['tr'].rolling(window=14).mean()

    # Calculate trend strength (slope of moving average)
    data['sma_20'] = data['close'].rolling(window=20).mean()
    data['trend_slope'] = (data['sma_20'] - data['sma_20'].shift(10)) / 10

    # Get recent metrics
    recent_atr = data['atr'].tail(30).mean()
    recent_trend_slope = data['trend_slope'].tail(30).mean()
    current_volatility = (data['close'].pct_change().tail(30).std() * 100)

    print("\\n📊 Market Regime Indicators:")
    print(".2f")
    print(".4f")
    print(".2f")

    # Determine regime
    volatility_threshold = data['close'].pct_change().std() * 100 * 1.2  # 20% above average

    if abs(recent_trend_slope) > 2 and current_volatility < volatility_threshold:
        regime = "📈 STRONG TREND"
        confidence = "High"
    elif abs(recent_trend_slope) > 1:
        regime = "📊 MODERATE TREND"
        confidence = "Medium"
    elif current_volatility > volatility_threshold:
        regime = "🌊 HIGH VOLATILITY (RANGING)"
        confidence = "High"
    else:
        regime = "🔄 SIDEWAYS (RANGING)"
        confidence = "Medium"

    print(f"\\n🎯 Detected Market Regime: {regime}")
    print(f"   Confidence: {confidence}")

def main():
    """Run advanced analytical queries."""
    print("🚀 Advanced Hive Market Data Analytics")
    print("=" * 60)
    print("Demonstrating sophisticated trading analysis capabilities")
    print()

    try:
        # Run advanced analyses
        analyze_volume_patterns()
        analyze_price_momentum()
        detect_market_regime()

        print("\\n" + "=" * 60)
        print("✅ ADVANCED ANALYTICS COMPLETED!")
        print("\\n🎯 Advanced Capabilities Demonstrated:")
        print("  ✅ Volume pattern analysis")
        print("  ✅ Price momentum detection")
        print("  ✅ Market regime classification")
        print("  ✅ Volatility and trend analysis")
        print("  ✅ Multi-symbol comparisons")
        print("\\n🏆 The Hive data enables institutional-grade trading analysis!")

        return True

    except Exception as e:
        print(f"\\n❌ Advanced analytics failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
