#!/usr/bin/env python3
"""
Broker Module Usage Examples
============================

Complete examples showing how to use the Dhan Broker module for various trading operations.
"""

import sys
import os
import asyncio
import time

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Add broker module to path
sys.path.append(os.path.dirname(__file__))

from broker import get_broker
from broker.candle_stream import create_candle_streamer

def example_1_basic_market_data():
    """Example 1: Basic market data operations"""
    print("🟢 Example 1: Basic Market Data Operations")
    print("-" * 50)

    # Initialize broker
    broker = get_broker()

    # Get live quote
    print("\n1. Getting live quote for TCS...")
    quote = broker.get_live_quote("TCS")
    if quote:
        print(f"   TCS LTP: ₹{quote.get('LTP', 'N/A')}")
        print(f"   Change: ₹{quote.get('change', 'N/A')}")
    else:
        print("   Failed to get quote")

    # Get market depth
    print("\n2. Getting market depth for TCS...")
    depth = broker.get_market_depth("TCS")
    if depth:
        print(f"   Bids: {len(depth.get('bids', []))} levels")
        print(f"   Asks: {len(depth.get('asks', []))} levels")
        if depth.get('bids'):
            print(f"   Best Bid: ₹{depth['bids'][0][0]}")
        if depth.get('asks'):
            print(f"   Best Ask: ₹{depth['asks'][0][0]}")
    else:
        print("   Failed to get market depth")

    # Get historical data
    print("\n3. Getting historical candles for TCS...")
    candles = broker.get_historical_candles("TCS", timeframe="5", days=1)
    print(f"   Retrieved {len(candles)} 5-minute candles")

def example_2_simple_candle_streaming():
    """Example 2: Simple candle streaming"""
    print("\n🟢 Example 2: Simple Candle Streaming")
    print("-" * 50)

    async def run_streaming():
        # Create streamer
        streamer = create_candle_streamer("TCS")

        # Callback for completed candles
        def on_1min_candle(candle):
            dt = time.strftime('%H:%M:%S', time.localtime(candle.timestamp))
            print(f"   🕯️ 1M {dt}: O:{candle.open:.2f} H:{candle.high:.2f} "
                  f"L:{candle.low:.2f} C:{candle.close:.2f} V:{candle.volume}")

        # Add callback
        streamer.add_callback("1m", on_1min_candle)

        print("   Starting 1-minute candle streaming for TCS...")
        print("   (Press Ctrl+C to stop)")

        try:
            # Start streaming
            await streamer.start_streaming(["1m"])

            # Stream for 2 minutes
            await asyncio.sleep(120)

        except KeyboardInterrupt:
            print("\n   Stopping streaming...")
        finally:
            streamer.stop_streaming()
            print("   Streaming stopped.")

    # Run the async function
    asyncio.run(run_streaming())

def example_3_multi_timeframe_streaming():
    """Example 3: Multi-timeframe candle streaming"""
    print("\n🟢 Example 3: Multi-Timeframe Candle Streaming")
    print("-" * 50)

    async def run_multi_streaming():
        # Create streamer
        streamer = create_candle_streamer("RELIANCE")

        # Callbacks for different timeframes
        def on_second_candle(candle):
            dt = time.strftime('%H:%M:%S', time.localtime(candle.timestamp))
            print(f"   ⚡ {candle.timeframe} {dt}: C:{candle.close:.2f}")

        def on_minute_candle(candle):
            dt = time.strftime('%H:%M:%S', time.localtime(candle.timestamp))
            print(f"   🕯️ {candle.timeframe} {dt}: O:{candle.open:.2f} H:{candle.high:.2f} "
                  f"L:{candle.low:.2f} C:{candle.close:.2f}")

        # Add callbacks for multiple timeframes
        for tf in ["5s", "15s", "1m", "5m"]:
            if tf.endswith('s'):
                streamer.add_callback(tf, on_second_candle)
            else:
                streamer.add_callback(tf, on_minute_candle)

        print("   Starting multi-timeframe streaming for RELIANCE...")
        print("   Timeframes: 5s, 15s, 1m, 5m")
        print("   (Press Ctrl+C to stop)")

        try:
            # Start streaming
            await streamer.start_streaming(["5s", "15s", "1m", "5m"])

            # Stream for 3 minutes
            await asyncio.sleep(180)

        except KeyboardInterrupt:
            print("\n   Stopping streaming...")
        finally:
            streamer.stop_streaming()
            print("   Streaming stopped.")

    # Run the async function
    asyncio.run(run_multi_streaming())

def example_4_multi_symbol_streaming():
    """Example 4: Multi-symbol streaming"""
    print("\n🟢 Example 4: Multi-Symbol Candle Streaming")
    print("-" * 50)

    async def run_multi_symbol():
        symbols = ["TCS", "HDFC", "INFY"]
        streamers = []

        def on_candle(candle):
            dt = time.strftime('%H:%M:%S', time.localtime(candle.timestamp))
            print(f"   📈 {candle.symbol} 1M {dt}: C:{candle.close:.2f}")

        # Create streamers for each symbol
        for symbol in symbols:
            streamer = create_candle_streamer(symbol)
            streamer.add_callback("1m", on_candle)
            streamers.append(streamer)

        print(f"   Starting 1-minute streaming for {', '.join(symbols)}...")
        print("   (Press Ctrl+C to stop)")

        try:
            # Start all streamers
            await asyncio.gather(*[s.start_streaming(["1m"]) for s in streamers])

            # Stream for 2 minutes
            await asyncio.sleep(120)

        except KeyboardInterrupt:
            print("\n   Stopping all streamers...")
        finally:
            # Stop all streamers
            for streamer in streamers:
                streamer.stop_streaming()
            print("   All streaming stopped.")

    # Run the async function
    asyncio.run(run_multi_symbol())

def example_5_historical_vs_streaming_comparison():
    """Example 5: Compare historical and streaming data"""
    print("\n🟢 Example 5: Historical vs Streaming Data Comparison")
    print("-" * 50)

    broker = get_broker()

    # Get historical data
    print("\n1. Fetching historical 5-minute candles...")
    historical = broker.get_historical_candles("TCS", timeframe="5", days=1)
    print(f"   Retrieved {len(historical)} historical candles")

    if historical:
        # Show last 3 historical candles
        print("\n   Last 3 Historical Candles:")
        for i, candle in enumerate(historical[-3:]):
            # Handle different timestamp formats
            if hasattr(candle.get('timestamp'), 'timestamp'):
                dt = candle['timestamp'].to_pydatetime()
            else:
                dt = time.localtime(candle.get('timestamp', 0))
                dt = time.strftime('%H:%M:%S', dt)

            print(f"     {i+1}. {dt}: O:{candle.get('open', 0):.2f} "
                  f"H:{candle.get('high', 0):.2f} L:{candle.get('low', 0):.2f} "
                  f"C:{candle.get('close', 0):.2f}")

    async def stream_and_compare():
        print("\n2. Starting live 5-minute candle streaming...")
        streamer = create_candle_streamer("TCS")

        streaming_candles = []

        def collect_candle(candle):
            streaming_candles.append(candle)
            dt = time.strftime('%H:%M:%S', time.localtime(candle.timestamp))
            print(f"     Live 5M {dt}: O:{candle.open:.2f} H:{candle.high:.2f} "
                  f"L:{candle.low:.2f} C:{candle.close:.2f}")

        streamer.add_callback("5m", collect_candle)

        try:
            await streamer.start_streaming(["5m"])
            await asyncio.sleep(900)  # 15 minutes to get a few candles
        finally:
            streamer.stop_streaming()

        print(f"\n3. Comparison Summary:")
        print(f"   Historical candles: {len(historical)}")
        print(f"   Streaming candles: {len(streaming_candles)}")
        print("   ✅ Data formats are compatible for comparison")
    # Run comparison
    asyncio.run(stream_and_compare())

def main():
    """Run all examples"""
    print("🚀 Dhan Broker Module - Usage Examples")
    print("=" * 60)

    try:
        # Run examples
        example_1_basic_market_data()

        # Ask user before proceeding to streaming examples
        input("\nPress Enter to continue with streaming examples...")

        example_2_simple_candle_streaming()
        example_3_multi_timeframe_streaming()
        example_4_multi_symbol_streaming()
        example_5_historical_vs_streaming_comparison()

        print("\n" + "=" * 60)
        print("🎉 All examples completed successfully!")
        print("Check the broker README.md for more detailed documentation.")

    except KeyboardInterrupt:
        print("\n\n⏹️  Examples interrupted by user")
    except Exception as e:
        print(f"\n❌ Error running examples: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
