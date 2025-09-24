#!/usr/bin/env python3
"""Advanced analytical queries for Hive market data."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

try:
    from adapters.data.hive_market_data_adapter import HiveMarketDataAdapter
except ImportError:
    from src.adapters.data.hive_market_data_adapter import HiveMarketDataAdapter

import pandas as pd
from datetime import datetime, timedelta

def analyze_market_hours():
    """Analyze trading activity by market hours."""
    print("🕐 MARKET HOURS ANALYSIS")
    print("=" * 50)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')
    symbol = 'M&M'

    # Get recent week of data
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')

    print(f"Analyzing market hours for {symbol} from {start_date} to {end_date}")

    data = adapter.get_symbol_data(symbol, start_date, end_date)

    if data.empty:
        print("❌ No data available")
        return

    # Extract trading hours (9:15 AM to 3:30 PM IST)
    data['hour'] = data['date'].dt.hour
    data['minute'] = data['date'].dt.minute
    data['time_slot'] = data['hour'].astype(str) + ':' + data['minute'].astype(str).str.zfill(2)

    # Group by time slot
    hourly_stats = data.groupby('time_slot').agg({
        'volume': ['sum', 'mean', 'count'],
        'close': ['mean', 'std'],
        'high': 'max',
        'low': 'min'
    }).round(2)

    # Flatten column names
    hourly_stats.columns = ['_'.join(col).strip() for col in hourly_stats.columns.values]
    hourly_stats = hourly_stats.reset_index()

    # Sort by volume
    hourly_stats = hourly_stats.sort_values('volume_sum', ascending=False)

    print("\n🔥 Top 10 Most Active Trading Times:")
    print("-" * 60)
    print("<10")
    print("-" * 60)

    for _, row in hourly_stats.head(10).iterrows():
        print("<10")

    # Market opening vs closing activity
    opening_times = ['09:15', '09:20', '09:25', '09:30']
    closing_times = ['15:15', '15:20', '15:25', '15:30']

    opening_data = data[data['time_slot'].isin(opening_times)]
    closing_data = data[data['time_slot'].isin(closing_times)]

    print("\n🏁 Market Opening Activity:")    if not opening_data.empty:
        avg_opening_volume = opening_data['volume'].mean()
        print(",.0f")

    print("\\n🏁 Market Closing Activity:")
    if not closing_data.empty:
        avg_closing_volume = closing_data['volume'].mean()
        print(",.0f")

def find_volume_spikes():
    """Identify significant volume spikes."""
    print("\\n💥 VOLUME SPIKE DETECTION")
    print("=" * 50)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')
    symbols = ['M&M', 'TCS', 'INFY']

    # Get recent data
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

    print(f"Detecting volume spikes from {start_date} to {end_date}")

    all_spikes = []

    for symbol in symbols:
        data = adapter.get_symbol_data(symbol, start_date, end_date)
        if len(data) < 50:  # Need enough data for analysis
            continue

        # Calculate rolling average volume (20-period)
        data['avg_volume'] = data['volume'].rolling(window=20).mean()

        # Find spikes (volume > 3x average)
        spikes = data[data['volume'] > data['avg_volume'] * 3].copy()
        spikes['symbol'] = symbol
        spikes['volume_ratio'] = (spikes['volume'] / spikes['avg_volume']).round(2)

        if not spikes.empty:
            all_spikes.append(spikes[['symbol', 'date', 'volume', 'avg_volume', 'volume_ratio', 'close']])

    if all_spikes:
        combined_spikes = pd.concat(all_spikes)
        combined_spikes = combined_spikes.sort_values('volume_ratio', ascending=False)

        print("\\n🚨 Top Volume Spikes Detected:")
        print("-" * 80)
        print("<8")
        print("-" * 80)

        for _, spike in combined_spikes.head(10).iterrows():
            print("<8")
    else:
        print("❌ No significant volume spikes detected")

def analyze_price_patterns():
    """Analyze price movement patterns."""
    print("\\n📈 PRICE PATTERN ANALYSIS")
    print("=" * 50)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')
    symbol = 'M&M'

    # Get 3 months of data
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=90)).strftime('%Y-%m-%d')

    print(f"Analyzing price patterns for {symbol} from {start_date} to {end_date}")

    data = adapter.get_symbol_data(symbol, start_date, end_date)
    if len(data) < 100:
        print("❌ Insufficient data for pattern analysis")
        return

    # Calculate returns
    data['returns'] = data['close'].pct_change()

    # Volatility analysis
    daily_volatility = data.groupby(data['date'].dt.date)['returns'].std() * 100

    print("\\n📊 Volatility Analysis:")
    print(f"  Average Daily Volatility: {daily_volatility.mean():.2f}%")
    print(f"  Highest Daily Volatility: {daily_volatility.max():.2f}%")
    print(f"  Lowest Daily Volatility: {daily_volatility.min():.2f}%")

    # Price momentum
    data['momentum_20'] = (data['close'] - data['close'].shift(20)) / data['close'].shift(20) * 100

    # Gap analysis (overnight gaps)
    daily_data = data.groupby(data['date'].dt.date).agg({
        'open': 'first',
        'close': 'last',
        'high': 'max',
        'low': 'min'
    })

    daily_data['prev_close'] = daily_data['close'].shift(1)
    daily_data['gap_pct'] = ((daily_data['open'] - daily_data['prev_close']) / daily_data['prev_close'] * 100).round(2)

    # Remove first row (no previous close)
    daily_data = daily_data.dropna()

    print("\\n🎯 Gap Analysis:")
    print(f"  Average Gap: {daily_data['gap_pct'].mean():.2f}%")
    print(f"  Largest Up Gap: {daily_data['gap_pct'].max():.2f}%")
    print(f"  Largest Down Gap: {daily_data['gap_pct'].min():.2f}%")
    print(f"  Gap > 1%: {len(daily_data[abs(daily_data['gap_pct']) > 1])} days")

    # Intraday range analysis
    data['daily_range'] = ((data['high'] - data['low']) / data['low'] * 100)
    avg_intraday_range = data.groupby(data['date'].dt.date)['daily_range'].max().mean()

    print("\\n📏 Intraday Range Analysis:")
    print(f"  Average Intraday Range: {avg_intraday_range:.2f}%")

def correlation_analysis():
    """Analyze correlations between symbols."""
    print("\\n🔗 CORRELATION ANALYSIS")
    print("=" * 50)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')
    symbols = ['M&M', 'TCS', 'INFY', 'RELIANCE']

    # Get recent month of data
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

    print(f"Analyzing correlations between {len(symbols)} symbols from {start_date} to {end_date}")

    # Collect daily close prices for each symbol
    symbol_data = {}

    for symbol in symbols:
        data = adapter.get_symbol_data(symbol, start_date, end_date)
        if not data.empty:
            daily_closes = data.groupby(data['date'].dt.date)['close'].last()
            symbol_data[symbol] = daily_closes

    if len(symbol_data) < 2:
        print("❌ Insufficient data for correlation analysis")
        return

    # Create correlation matrix
    df = pd.DataFrame(symbol_data)
    correlation_matrix = df.corr().round(3)

    print("\\n📊 Price Correlation Matrix:")
    print("-" * 50)
    print(correlation_matrix.to_string())

    # Find most correlated pairs
    correlations = []
    for i in range(len(symbols)):
        for j in range(i+1, len(symbols)):
            sym1, sym2 = symbols[i], symbols[j]
            corr = correlation_matrix.loc[sym1, sym2]
            correlations.append((sym1, sym2, corr))

    correlations.sort(key=lambda x: abs(x[2]), reverse=True)

    print("\\n💑 Most Correlated Pairs:")
    for sym1, sym2, corr in correlations[:3]:
        strength = "Strong" if abs(corr) > 0.7 else "Moderate" if abs(corr) > 0.5 else "Weak"
        direction = "Positive" if corr > 0 else "Negative"
        print(".3f")

def market_breadth():
    """Analyze market breadth indicators."""
    print("\\n🌊 MARKET BREADTH ANALYSIS")
    print("=" * 50)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')

    # Get sample of symbols for breadth analysis
    all_symbols = adapter.get_available_symbols()
    sample_symbols = all_symbols[:20]  # Use first 20 for analysis

    # Get recent data
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d')

    print(f"Analyzing market breadth for {len(sample_symbols)} symbols from {start_date} to {end_date}")

    daily_performance = []

    for symbol in sample_symbols:
        try:
            data = adapter.get_symbol_data(symbol, start_date, end_date)
            if not data.empty and len(data) > 1:
                start_price = data.iloc[0]['close']
                end_price = data.iloc[-1]['close']
                daily_return = (end_price - start_price) / start_price * 100

                daily_performance.append({
                    'symbol': symbol,
                    'return_pct': daily_return,
                    'direction': 'up' if daily_return > 0 else 'down'
                })
        except:
            continue

    if not daily_performance:
        print("❌ No data for breadth analysis")
        return

    # Calculate breadth indicators
    total_stocks = len(daily_performance)
    advancing = len([s for s in daily_performance if s['direction'] == 'up'])
    declining = len([s for s in daily_performance if s['direction'] == 'down'])

    advance_decline_ratio = advancing / declining if declining > 0 else float('inf')

    print("\\n📊 Market Breadth Indicators:")
    print(f"  Total Stocks Analyzed: {total_stocks}")
    print(f"  Advancing Stocks: {advancing}")
    print(f"  Declining Stocks: {declining}")
    print(".2f")

    if advance_decline_ratio > 1.5:
        print("📈 Market Breadth: STRONG BULLISH")
    elif advance_decline_ratio > 1.0:
        print("📊 Market Breadth: MODERATELY BULLISH")
    elif advance_decline_ratio > 0.67:
        print("📉 Market Breadth: MODERATELY BEARISH")
    else:
        print("📉 Market Breadth: STRONG BEARISH")

    # Average performance
    avg_return = sum(s['return_pct'] for s in daily_performance) / len(daily_performance)
    print(".2f")

def main():
    """Run advanced analytical queries."""
    print("🚀 Advanced Hive Market Data Analytics")
    print("=" * 60)
    print("Demonstrating sophisticated trading analysis queries")
    print()

    try:
        # Run advanced analyses
        analyze_market_hours()
        find_volume_spikes()
        analyze_price_patterns()
        correlation_analysis()
        market_breadth()

        print("\\n" + "=" * 60)
        print("✅ ADVANCED ANALYTICS COMPLETED!")
        print("\\n🎯 Advanced Query Capabilities Demonstrated:")
        print("  ✅ Market hours analysis")
        print("  ✅ Volume spike detection")
        print("  ✅ Price pattern analysis")
        print("  ✅ Correlation analysis")
        print("  ✅ Market breadth indicators")
        print("  ✅ Intraday trading insights")
        print("\\n🏆 The Hive data enables sophisticated algorithmic trading strategies!")

        return True

    except Exception as e:
        print(f"\\n❌ Advanced analytics failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
