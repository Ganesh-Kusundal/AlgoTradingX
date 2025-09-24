#!/usr/bin/env python3
"""
Real-time Candle Streaming Interface
====================================

Provides WebSocket-based real-time candlestick data streaming for multiple timeframes:
- Second-level: 1s, 3s, 5s, 10s, 15s
- Minute-level: 1m, 3m, 5m, 10m, 15m

Features:
- Multi-timeframe candle aggregation
- Real-time tick-to-candle conversion
- Event-driven callbacks
- Volume and price tracking
- Automatic candle completion and new candle creation
"""

import asyncio
import time
import threading
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging

from broker.tradehull_broker import get_broker

logger = logging.getLogger(__name__)

@dataclass
class Candle:
    """Represents a candlestick with OHLCV data."""
    symbol: str
    timeframe: str  # '1s', '3s', '5s', '10s', '15s', '1m', '3m', '5m', '10m', '15m'
    timestamp: float  # Start time of candle
    open: float
    high: float
    low: float
    close: float
    volume: int
    trades: int = 0  # Number of trades in this candle

    def to_dict(self) -> Dict[str, Any]:
        """Convert candle to dictionary format."""
        return {
            'symbol': self.symbol,
            'timeframe': self.timeframe,
            'timestamp': self.timestamp,
            'datetime': datetime.fromtimestamp(self.timestamp).isoformat(),
            'open': self.open,
            'high': self.high,
            'low': self.low,
            'close': self.close,
            'volume': self.volume,
            'trades': self.trades
        }

    def __str__(self) -> str:
        return f"{self.symbol} {self.timeframe} | O:{self.open:.2f} H:{self.high:.2f} L:{self.low:.2f} C:{self.close:.2f} V:{self.volume}"

class CandleAggregator:
    """Aggregates tick data into candles for multiple timeframes."""

    def __init__(self, symbol: str):
        self.symbol = symbol
        self.candles: Dict[str, Candle] = {}  # timeframe -> current candle
        self.completed_candles: Dict[str, List[Candle]] = {}  # timeframe -> list of completed candles

        # Timeframe configurations (in seconds)
        self.timeframes = {
            # Second-level
            '1s': 1,
            '3s': 3,
            '5s': 5,
            '10s': 10,
            '15s': 15,
            # Minute-level
            '1m': 60,
            '3m': 180,
            '5m': 300,
            '10m': 600,
            '15m': 900,
        }

        # Initialize completed candles lists
        for tf in self.timeframes.keys():
            self.completed_candles[tf] = []

    def _get_candle_start_time(self, current_time: float, timeframe: str) -> float:
        """Calculate the start time for a candle based on timeframe."""
        interval_seconds = self.timeframes[timeframe]

        if timeframe.endswith('s'):
            # For seconds, align to exact second boundaries
            return (current_time // interval_seconds) * interval_seconds
        elif timeframe.endswith('m'):
            # For minutes, align to exact minute boundaries
            return (current_time // interval_seconds) * interval_seconds
        else:
            return current_time

    def _create_new_candle(self, price: float, volume: int, timestamp: float, timeframe: str) -> Candle:
        """Create a new candle with initial price."""
        start_time = self._get_candle_start_time(timestamp, timeframe)
        return Candle(
            symbol=self.symbol,
            timeframe=timeframe,
            timestamp=start_time,
            open=price,
            high=price,
            low=price,
            close=price,
            volume=volume,
            trades=1
        )

    def _is_candle_complete(self, candle: Candle, current_time: float, timeframe: str) -> bool:
        """Check if a candle is complete based on timeframe."""
        interval_seconds = self.timeframes[timeframe]
        return current_time >= candle.timestamp + interval_seconds

    def update_tick(self, price: float, volume: int, timestamp: float):
        """Update all timeframes with a new tick."""
        for timeframe in self.timeframes.keys():
            self._update_candle_for_timeframe(price, volume, timestamp, timeframe)

    def _update_candle_for_timeframe(self, price: float, volume: int, timestamp: float, timeframe: str):
        """Update or create candle for a specific timeframe."""
        current_candle = self.candles.get(timeframe)

        if current_candle is None:
            # No current candle, create new one
            self.candles[timeframe] = self._create_new_candle(price, volume, timestamp, timeframe)
            return

        # Check if current candle is still valid (within timeframe)
        if not self._is_candle_complete(current_candle, timestamp, timeframe):
            # Update existing candle
            current_candle.high = max(current_candle.high, price)
            current_candle.low = min(current_candle.low, price)
            current_candle.close = price
            current_candle.volume += volume
            current_candle.trades += 1
        else:
            # Current candle is complete, save it and create new one
            self.completed_candles[timeframe].append(current_candle)
            self.candles[timeframe] = self._create_new_candle(price, volume, timestamp, timeframe)

    def get_current_candles(self) -> Dict[str, Candle]:
        """Get current (incomplete) candles for all timeframes."""
        return self.candles.copy()

    def get_completed_candles(self, timeframe: str, count: int = 10) -> List[Candle]:
        """Get last N completed candles for a timeframe."""
        candles = self.completed_candles.get(timeframe, [])
        return candles[-count:] if candles else []

    def get_all_completed_candles(self) -> Dict[str, List[Candle]]:
        """Get all completed candles for all timeframes."""
        return self.completed_candles.copy()

    def force_complete_all_candles(self, current_time: float):
        """Force complete all current candles (useful for shutdown)."""
        for timeframe, candle in self.candles.items():
            if candle:
                self.completed_candles[timeframe].append(candle)

        # Clear current candles
        self.candles.clear()

class CandleStreamer:
    """
    Real-time candle streaming interface using WebSocket tick data.
    """

    def __init__(self, symbol: str):
        self.symbol = symbol
        self.aggregator = CandleAggregator(symbol)
        self.callbacks: Dict[str, List[Callable]] = {}  # timeframe -> list of callbacks
        self.running = False
        self.stream_task: Optional[asyncio.Task] = None

        # Initialize callbacks dict
        for tf in self.aggregator.timeframes.keys():
            self.callbacks[tf] = []

    def add_callback(self, timeframe: str, callback: Callable):
        """Add callback function for completed candles of a timeframe."""
        if timeframe in self.callbacks:
            self.callbacks[timeframe].append(callback)
        else:
            logger.warning(f"Unknown timeframe: {timeframe}")

    def remove_callback(self, timeframe: str, callback: Callable):
        """Remove callback function for a timeframe."""
        if timeframe in self.callbacks:
            try:
                self.callbacks[timeframe].remove(callback)
            except ValueError:
                pass

    def _tick_callback(self, tick_data):
        """Process incoming tick data and update candles."""
        # Debug: Log all incoming tick data
        print(f"🔍 TICK RECEIVED: {tick_data}")

        if not tick_data or not isinstance(tick_data, dict):
            print("❌ Invalid tick data format")
            return

        try:
            # Extract price and volume from tick data
            price = None
            volume = 0
            timestamp = time.time()

            if tick_data.get('type') == 'Ticker Data':
                price_str = tick_data.get('LTP')
                volume = 1  # Assume 1 share per tick for ticker data
                print(f"📊 Processing Ticker: LTP={price_str}")

                # Convert string price to float
                try:
                    price = float(price_str) if price_str else None
                except (ValueError, TypeError):
                    price = None

            elif tick_data.get('type') in ['Quote Data', 'Full Data']:
                price_str = tick_data.get('LTP')
                volume = tick_data.get('LTQ', 1)
                print(f"📊 Processing {tick_data.get('type')}: LTP={price_str}, Volume={volume}")

                # Convert string price to float
                try:
                    price = float(price_str) if price_str else None
                except (ValueError, TypeError):
                    price = None
            else:
                price = None

            if price and isinstance(price, (int, float)) and price > 0:
                print(f"✅ Valid price: {price}, updating candles...")
                # Update all timeframes with this tick
                self.aggregator.update_tick(float(price), volume, timestamp)

                # Check for completed candles and trigger callbacks
                self._check_and_trigger_callbacks()

                # Debug: Show current candle state
                current = self.aggregator.get_current_candles()
                if current:
                    print(f"📈 Current candles: {list(current.keys())}")
                    for tf, candle in current.items():
                        if candle:
                            print(f"   {tf}: O={candle.open:.2f} H={candle.high:.2f} L={candle.low:.2f} C={candle.close:.2f}")
            else:
                print(f"❌ Invalid price: {price} (from: {tick_data.get('LTP')})")

        except Exception as e:
            logger.error(f"Error processing tick data: {e}")
            import traceback
            traceback.print_exc()

    def _check_and_trigger_callbacks(self):
        """Check for completed candles and trigger callbacks."""
        for timeframe, callbacks in self.callbacks.items():
            completed_candles = self.aggregator.get_completed_candles(timeframe, count=1)
            if completed_candles:
                latest_candle = completed_candles[-1]
                for callback in callbacks:
                    try:
                        callback(latest_candle)
                    except Exception as e:
                        logger.error(f"Error in callback for {timeframe}: {e}")

    async def start_streaming(self, timeframes: List[str] = None):
        """
        Start streaming candles for specified timeframes.

        Args:
            timeframes: List of timeframes to enable (e.g., ['1s', '5s', '1m', '5m'])
                       If None, enables all timeframes.
        """
        if self.running:
            logger.warning("Candle streaming already running")
            return

        if timeframes is None:
            timeframes = list(self.aggregator.timeframes.keys())

        # Validate timeframes
        valid_timeframes = [tf for tf in timeframes if tf in self.aggregator.timeframes]
        if not valid_timeframes:
            logger.error("No valid timeframes specified")
            return

        self.running = True
        logger.info(f"Starting candle streaming for {self.symbol} with timeframes: {valid_timeframes}")

        try:
            # Start the tick data stream
            # Note: We don't await here because we want it to run indefinitely
            # The stream will continue until stopped
            asyncio.create_task(self._run_indefinite_tick_stream())

        except Exception as e:
            logger.error(f"Error in candle streaming: {e}")
            self.running = False

    async def _run_indefinite_tick_stream(self):
        """Run indefinite tick streaming for candle aggregation."""
        try:
            broker = get_broker()
            
            # Use the broker's live market data streaming capability
            logger.info(f"📡 Starting tick stream for {self.symbol}")
            
            # Create a simple polling loop for live data
            # In a real implementation, this would use WebSocket streaming
            while self.running:
                try:
                    # Get live quote data (simulating tick data)
                    quote_data = broker.get_quote_data([self.symbol])
                    if quote_data and self.symbol.upper() in quote_data:
                        symbol_data = quote_data[self.symbol.upper()]
                        
                        # Convert to tick format
                        tick_data = {
                            'LTP': symbol_data.get('LTP', 0),
                            'volume': symbol_data.get('volume', 0),
                            'LTT': symbol_data.get('LTT', 0),
                            'symbol': self.symbol
                        }
                        
                        if tick_data['LTP'] > 0:
                            self._tick_callback(tick_data)
                    
                    await asyncio.sleep(1)  # Poll every second
                    
                except Exception as e:
                    logger.error(f"❌ Error getting tick data: {e}")
                    await asyncio.sleep(2)  # Wait longer before retrying
                    if not self.running:
                        break

            logger.info("Tick streaming loop ended")

        except Exception as e:
            logger.error(f"❌ Error in indefinite tick streaming: {e}")
        finally:
            self.running = False

    def stop_streaming(self):
        """Stop candle streaming."""
        if not self.running:
            logger.warning("Candle streaming not running")
            return

        self.running = False
        logger.info(f"Stopping candle streaming for {self.symbol}")

        # Force complete all current candles
        self.aggregator.force_complete_all_candles(time.time())

        # Trigger final callbacks for any remaining completed candles
        self._check_and_trigger_callbacks()

    def get_current_candles(self, timeframes: List[str] = None) -> Dict[str, Candle]:
        """Get current (incomplete) candles for specified timeframes."""
        current = self.aggregator.get_current_candles()
        if timeframes:
            return {tf: current[tf] for tf in timeframes if tf in current}
        return current

    def get_completed_candles(self, timeframe: str, count: int = 10) -> List[Candle]:
        """Get last N completed candles for a timeframe."""
        return self.aggregator.get_completed_candles(timeframe, count)

    def get_all_completed_candles(self) -> Dict[str, List[Candle]]:
        """Get all completed candles for all timeframes."""
        return self.aggregator.get_all_completed_candles()

# Global streamers registry
_active_streamers: Dict[str, CandleStreamer] = {}

def create_candle_streamer(symbol: str) -> CandleStreamer:
    """Create or get existing candle streamer for a symbol."""
    if symbol not in _active_streamers:
        _active_streamers[symbol] = CandleStreamer(symbol)
    return _active_streamers[symbol]

def get_candle_streamer(symbol: str) -> Optional[CandleStreamer]:
    """Get existing candle streamer for a symbol."""
    return _active_streamers.get(symbol)

def stop_all_candle_streamers():
    """Stop all active candle streamers."""
    for symbol, streamer in _active_streamers.items():
        streamer.stop_streaming()
    _active_streamers.clear()

# Convenience functions
async def stream_candles(symbol: str, timeframes: List[str] = None,
                        callback: Callable = None, duration: int = 60):
    """
    Convenience function to stream candles for a symbol.

    Args:
        symbol: Trading symbol
        timeframes: List of timeframes (if None, uses all)
        callback: Callback function for completed candles
        duration: How long to stream in seconds
    """
    streamer = create_candle_streamer(symbol)

    # Add callback if provided
    if callback:
        if timeframes:
            for tf in timeframes:
                streamer.add_callback(tf, callback)
        else:
            for tf in streamer.aggregator.timeframes.keys():
                streamer.add_callback(tf, callback)

    # Start streaming
    await streamer.start_streaming(timeframes)

    # Wait for specified duration
    await asyncio.sleep(duration)

    # Stop streaming
    streamer.stop_streaming()

    return streamer

def demo_candle_callback(candle: Candle):
    """Demo callback function for completed candles."""
    print(f"📊 {candle}")

if __name__ == "__main__":
    # Demo usage
    async def demo():
        print("🚀 CANDLE STREAMING DEMO")
        print("=" * 50)

        # Create streamer for TCS
        streamer = create_candle_streamer("TCS")

        # Add demo callback for 5-second candles
        streamer.add_callback("5s", demo_candle_callback)
        streamer.add_callback("1m", demo_candle_callback)

        print("Starting 30-second demo for TCS with 5s and 1m candles...")
        await streamer.start_streaming(["5s", "1m"])

        # Run for 30 seconds
        await asyncio.sleep(30)

        # Stop streaming
        streamer.stop_streaming()

        # Show final results
        print("\n" + "=" * 50)
        print("FINAL RESULTS:")

        completed = streamer.get_all_completed_candles()
        for tf, candles in completed.items():
            print(f"\n{tf.upper()} CANDLE HISTORY ({len(candles)} candles):")
            for candle in candles[-5:]:  # Show last 5
                print(f"  {candle}")

        print("\n✅ Demo completed!")

    asyncio.run(demo())
