#!/usr/bin/env python3
"""Comprehensive query demonstrations for Hive market data."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

try:
    from adapters.data.hive_market_data_adapter import HiveMarketDataAdapter
except ImportError:
    from src.adapters.data.hive_market_data_adapter import HiveMarketDataAdapter

import pandas as pd
from datetime import datetime, timedelta

def run_symbol_analysis():
    """Analyze individual symbols."""
    print("📊 INDIVIDUAL SYMBOL ANALYSIS")
    print("=" * 50)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')

    # Test with a symbol that has recent data
    symbol = 'M&M'  # From our earlier testing

    # Get recent data
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

    print(f"Analyzing {symbol} from {start_date} to {end_date}")

    data = adapter.get_symbol_data(symbol, start_date, end_date)

    if data.empty:
        print("❌ No data found for analysis")
        return

    print(f"✅ Retrieved {len(data)} records")

    # Basic statistics
    print("\n📈 Price Statistics:")
    print(f"  High: ₹{data['high'].max():.2f}")
    print(f"  Low: ₹{data['low'].min():.2f}")
    print(f"  Average Price: ₹{data['close'].mean():.2f}")
    print(f"  Price Range: ₹{data['high'].max() - data['low'].min():.2f}")

    # Volume analysis
    print("\n📊 Volume Analysis:")
    print(f"  Total Volume: {data['volume'].sum():,.0f}")
    print(f"  Average Daily Volume: {data.groupby(data['date'].dt.date)['volume'].sum().mean():,.0f}")
    print(f"  Max Single Bar Volume: {data['volume'].max():,.0f}")

    # Volatility analysis
    daily_returns = data.groupby(data['date'].dt.date)['close'].agg(['first', 'last'])
    daily_returns['return'] = (daily_returns['last'] - daily_returns['first']) / daily_returns['first'] * 100

    print("\n📈 Daily Performance:")
    print(f"  Days analyzed: {len(daily_returns)}")
    print(f"  Positive days: {len(daily_returns[daily_returns['return'] > 0])}")
    print(f"  Negative days: {len(daily_returns[daily_returns['return'] < 0])}")
    print(f"  Average daily return: {daily_returns['return'].mean():.2f}%")

    return data

def run_multi_symbol_comparison():
    """Compare multiple symbols."""
    print("\\n🔄 MULTI-SYMBOL COMPARISON")
    print("=" * 50)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')
    symbols = ['M&M', 'TCS', 'INFY', 'RELIANCE', 'HDFCBANK']  # Common stocks

    # Get recent 7 days of data
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')

    print(f"Comparing {len(symbols)} symbols from {start_date} to {end_date}")

    results = []
    for symbol in symbols:
        try:
            data = adapter.get_symbol_data(symbol, start_date, end_date)
            if not data.empty:
                # Calculate metrics
                start_price = data.iloc[0]['close']
                end_price = data.iloc[-1]['close']
                return_pct = (end_price - start_price) / start_price * 100
                avg_volume = data['volume'].mean()
                volatility = data['close'].pct_change().std() * 100

                results.append({
                    'symbol': symbol,
                    'records': len(data),
                    'start_price': start_price,
                    'end_price': end_price,
                    'return_pct': return_pct,
                    'avg_volume': avg_volume,
                    'volatility': volatility
                })
        except Exception as e:
            print(f"⚠️  Error with {symbol}: {e}")

    if not results:
        print("❌ No data retrieved for comparison")
        return

    # Display comparison table
    print("\\n📊 7-Day Performance Comparison:")
    print("-" * 80)
    print("<12")
    print("-" * 80)

    for result in results:
        print("<12")

    return results

def run_intraday_patterns():
    """Analyze intraday trading patterns."""
    print("\\n⏰ INTRADAY PATTERN ANALYSIS")
    print("=" * 50)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')
    symbol = 'M&M'

    # Get one day of detailed data
    target_date = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
    print(f"Analyzing intraday patterns for {symbol} on {target_date}")

    data = adapter.get_symbol_data(symbol, target_date, target_date)

    if data.empty:
        print("❌ No intraday data available")
        return

    # Extract hour from timestamp
    data['hour'] = data['date'].dt.hour
    data['minute'] = data['date'].dt.minute

    # Hourly volume analysis
    hourly_volume = data.groupby('hour')['volume'].sum()
    hourly_price = data.groupby('hour')['close'].last()

    print("\\n📊 Hourly Volume Distribution:")
    for hour, volume in hourly_volume.items():
        print("2d")

    print("\\n📈 Hourly Price Movement:")
    print(f"  Opening Price: ₹{data.iloc[0]['open']:.2f}")
    for hour in range(9, 16):  # Typical trading hours
        if hour in hourly_price.index:
            price = hourly_price[hour]
            print("2d")

    # Peak trading times
    peak_hour = hourly_volume.idxmax()
    peak_volume = hourly_volume.max()
    print(f"\\n🔥 Peak Trading Hour: {peak_hour}:00 with {peak_volume:,.0f} volume")

    return data

def run_technical_analysis():
    """Perform basic technical analysis."""
    print("\\n📈 TECHNICAL ANALYSIS")
    print("=" * 50)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')
    symbol = 'M&M'

    # Get 30 days of data
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

    print(f"Technical analysis for {symbol} ({start_date} to {end_date})")

    data = adapter.get_symbol_data(symbol, start_date, end_date)

    if len(data) < 20:
        print("❌ Insufficient data for technical analysis")
        return

    # Calculate moving averages
    data = data.sort_values('date')
    data['SMA_20'] = data['close'].rolling(window=20).mean()
    data['SMA_50'] = data['close'].rolling(window=50).mean()

    # Calculate RSI (simplified)
    def calculate_rsi(prices, period=14):
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))

    data['RSI'] = calculate_rsi(data['close'])

    # Get latest values
    latest = data.iloc[-1]
    prev_sma20 = data.iloc[-2]['SMA_20'] if len(data) > 1 else None

    print("\\n📊 Latest Technical Indicators:")
    print(".2f")
    print(".2f")
    print(".2f")

    if prev_sma20 and latest['SMA_20']:
        if latest['close'] > latest['SMA_20'] and (prev_sma20 <= latest['SMA_20'] or prev_sma20 is None):
            print("📈 Signal: Price above SMA(20) - BULLISH")
        elif latest['close'] < latest['SMA_20']:
            print("📉 Signal: Price below SMA(20) - BEARISH")

    if latest['RSI']:
        if latest['RSI'] > 70:
            print("⚠️  RSI > 70: Potentially overbought")
        elif latest['RSI'] < 30:
            print("🎯 RSI < 30: Potentially oversold")
        else:
            print("✅ RSI in neutral zone")

    return data

def run_market_overview():
    """Provide market overview statistics."""
    print("\\n🌍 MARKET OVERVIEW")
    print("=" * 50)

    adapter = HiveMarketDataAdapter(hive_data_dir='data_hive_5min')

    # Get all available symbols
    symbols = adapter.get_available_symbols()
    print(f"📊 Total symbols available: {len(symbols)}")

    # Sample some symbols for analysis
    sample_symbols = symbols[:10]  # First 10 for performance

    print(f"\\nAnalyzing sample of {len(sample_symbols)} symbols...")

    market_stats = []
    recent_date = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')

    for symbol in sample_symbols:
        try:
            data = adapter.get_symbol_data(symbol, recent_date, recent_date)
            if not data.empty:
                close_price = data.iloc[-1]['close']
                volume = data['volume'].sum()
                high = data['high'].max()
                low = data['low'].min()
                daily_range = (high - low) / low * 100  # % range

                market_stats.append({
                    'symbol': symbol,
                    'close': close_price,
                    'volume': volume,
                    'daily_range_pct': daily_range
                })
        except Exception as e:
            continue

    if market_stats:
        # Sort by volume for most active
        market_stats.sort(key=lambda x: x['volume'], reverse=True)

        print("\\n📊 Most Active Stocks (by volume):")
        print("-" * 60)
        print("<12")
        print("-" * 60)

        for stat in market_stats[:5]:
            print("<12")

        # Average market metrics
        avg_volume = sum(s['volume'] for s in market_stats) / len(market_stats)
        avg_range = sum(s['daily_range_pct'] for s in market_stats) / len(market_stats)

        print(".0f")
        print(".2f")

    return market_stats

def main():
    """Run all query demonstrations."""
    print("🚀 Hive Market Data Query Demonstrations")
    print("=" * 60)
    print("Testing various analytical queries on 5-minute market data")
    print()

    try:
        # Run different types of analyses
        symbol_data = run_symbol_analysis()
        comparison_data = run_multi_symbol_comparison()
        intraday_data = run_intraday_patterns()
        technical_data = run_technical_analysis()
        market_data = run_market_overview()

        print("\\n" + "=" * 60)
        print("✅ ALL QUERY DEMONSTRATIONS COMPLETED!")
        print("\\n📊 Query Capabilities Demonstrated:")
        print("  ✅ Individual symbol analysis")
        print("  ✅ Multi-symbol comparisons")
        print("  ✅ Intraday pattern analysis")
        print("  ✅ Technical indicators")
        print("  ✅ Market overview statistics")
        print("  ✅ Real-time data access")
        print("\\n🎯 The Hive data provides comprehensive market analysis capabilities!")

        return True

    except Exception as e:
        print(f"\\n❌ Query demonstrations failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
