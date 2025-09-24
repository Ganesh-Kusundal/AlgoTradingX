# Dhan Broker Module

A professional-grade Python interface for Dhan Trading APIs with real-time WebSocket streaming and advanced market data capabilities.

## 🚀 Features

- **Real-time WebSocket Streaming** - Live tick, quote, and depth data
- **Multi-timeframe Candle Aggregation** - Automatic OHLCV calculation from tick data
- **Historical Data Retrieval** - OHLCV candles with flexible timeframes
- **20-level Market Depth** - Complete order book data
- **Event-driven Architecture** - Non-blocking callbacks for data processing
- **Singleton Pattern** - Efficient resource management
- **Robust Error Handling** - Production-ready reliability
- **Comprehensive Logging** - Full audit trail
- **Advanced Order Management** - Bracket orders, cover orders, trailing stops

## 📋 Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Core Functionality](#core-functionality)
- [Advanced Usage](#advanced-usage)
- [API Reference](#api-reference)
- [Troubleshooting](#troubleshooting)

## 📦 Installation

### Prerequisites
- Python 3.8+
- Dhan trading account with API credentials
- Required dependencies (automatically installed)

### Setup
1. **Install dependencies:**
   ```bash
   pip install dhanhq pandas python-dotenv
   ```

2. **Configure credentials:**
   Create a `.env` file in your project root:
   ```env
   DHAN_CLIENT_ID=your_client_id
   DHAN_API_TOKEN=your_api_token
   ```

## 🚀 Quick Start

### Basic Usage

```python
import sys
import os
sys.path.append('path/to/broker')

from broker import get_broker

# Initialize broker (singleton pattern)
broker = get_broker()

# Get live market quote
quote = broker.get_live_quote("TCS")
print(f"TCS LTP: ₹{quote['LTP']}")

# Get historical candles
candles = broker.get_historical_candles("TCS", timeframe="5", days=1)
print(f"Retrieved {len(candles)} 5-minute candles")
```

### Real-time Candle Streaming

```python
from broker.candle_stream import create_candle_streamer
import asyncio

def on_candle_complete(candle):
    print(f"🕯️ {candle.symbol} {candle.timeframe} | "
          f"OHLC({candle.open:.2f}, {candle.high:.2f}, {candle.low:.2f}, {candle.close:.2f})")

# Create 1-minute candle streamer
streamer = create_candle_streamer("TCS")

# Add callback for completed candles
streamer.add_callback("1m", on_candle_complete)

# Start streaming multiple timeframes
await streamer.start_streaming(["1s", "3s", "5s", "10s", "15s", "1m", "3m", "5m", "10m", "15m"])

# Stream for 5 minutes
await asyncio.sleep(300)

# Stop streaming
streamer.stop_streaming()
```

### Advanced Order Placement

```python
# Place bracket order with trailing stop
order_id = broker.place_bracket_order(
    tradingsymbol="RELIANCE",
    exchange="NSE",
    transaction_type="BUY",
    quantity=10,
    entry_price=2500.0,
    target_price=2550.0,
    stop_loss_price=2450.0,
    trailing_jump=5.0
)

# Monitor order status
orders = broker.get_super_orders()
```

## ⚙️ Configuration

### Environment Variables
Create a `.env` file in your project root:

```env
# Dhan API Credentials
DHAN_CLIENT_ID=your_client_id_here
DHAN_API_TOKEN=your_access_token_here

# Optional: Logging Level
LOG_LEVEL=INFO
```

### Broker Initialization

```python
from broker import get_broker

# Automatic credential loading from .env
broker = get_broker()

# Manual credential specification
broker = get_broker(client_id="your_id", access_token="your_token")
```

## 🎯 Core Functionality

### Market Data Operations

#### Live Quotes
```python
# Get live quote for a symbol
quote = broker.get_live_quote("TCS")
# Returns: {'LTP': 3134.50, 'change': 12.30, 'change_percent': 0.39, ...}
```

#### Market Depth
```python
# Get 20-level market depth
depth = broker.get_market_depth("TCS")
# Returns: {'bids': [[price, quantity], ...], 'asks': [[price, quantity], ...]}
```

#### Historical Data
```python
# Get historical candles
candles = broker.get_historical_candles(
    symbol="TCS",
    timeframe="1",  # 1, 5, 15 minutes, 1D
    days=1         # Number of days of data
)
# Returns: [{'timestamp': 1234567890, 'open': 3130.0, 'high': 3135.0, ...}, ...]
```

### Real-time Streaming

#### Basic Streaming
```python
def tick_callback(data):
    print(f"Tick: {data['LTP']} at {data['LTT']}")

# Stream live tick data
broker.stream_live_data(["TCS"], callback=tick_callback, data_type="ticker")
```

#### Advanced Candle Streaming
```python
from broker.candle_stream import create_candle_streamer
import asyncio

async def stream_candles():
    streamer = create_candle_streamer("TCS")

    def on_1min_candle(candle):
        print(f"1M: O:{candle.open} H:{candle.high} L:{candle.low} C:{candle.close}")

    streamer.add_callback("1m", on_1min_candle)
    await streamer.start_streaming(["1m"])

    # Stream for 10 minutes
    await asyncio.sleep(600)
    streamer.stop_streaming()
```

## 🔧 Advanced Usage

### Multi-symbol Streaming

```python
from broker.candle_stream import create_candle_streamer
import asyncio

async def multi_symbol_stream():
    symbols = ["TCS", "RELIANCE", "HDFC", "INFY"]

    def on_candle(candle):
        print(f"{candle.symbol}: {candle.close}")

    streamers = []
    for symbol in symbols:
        streamer = create_candle_streamer(symbol)
        streamer.add_callback("1m", on_candle)
        streamers.append(streamer)

    # Start all streamers
    await asyncio.gather(*[s.start_streaming(["1m"]) for s in streamers])

    # Run for 5 minutes
    await asyncio.sleep(300)

    # Stop all
    for streamer in streamers:
        streamer.stop_streaming()
```

### Custom Timeframe Aggregation

```python
# Stream multiple timeframes simultaneously
timeframes = ["1s", "5s", "10s", "30s", "1m", "5m", "15m"]

streamer = create_candle_streamer("TCS")

def log_candle(candle):
    print(f"{candle.timeframe}: {candle.close}")

for tf in timeframes:
    streamer.add_callback(tf, log_candle)

await streamer.start_streaming(timeframes)
```

## 📚 API Reference

### Broker Methods

| Method | Description | Parameters |
|--------|-------------|------------|
| `get_live_quote(symbol)` | Get live market quote | symbol: str |
| `get_market_depth(symbol)` | Get 20-level market depth | symbol: str |
| `get_historical_candles(symbol, timeframe, days)` | Get historical OHLCV | symbol: str, timeframe: str, days: int |
| `stream_live_data(symbols, callback, data_type)` | Stream real-time data | symbols: list, callback: func, data_type: str |

### Candle Streamer Methods

| Method | Description | Parameters |
|--------|-------------|------------|
| `add_callback(timeframe, callback)` | Add candle completion callback | timeframe: str, callback: func |
| `start_streaming(timeframes)` | Start streaming for timeframes | timeframes: list |
| `stop_streaming()` | Stop all streaming | - |
| `get_current_candles(timeframes)` | Get current candle state | timeframes: list |
| `get_completed_candles(timeframe, count)` | Get completed candles | timeframe: str, count: int |

### Timeframes

- **Seconds:** `"1s"`, `"3s"`, `"5s"`, `"10s"`, `"15s"`
- **Minutes:** `"1m"`, `"3m"`, `"5m"`, `"10m"`, `"15m"`
- **Historical:** `"1"`, `"5"`, `"15"` (minutes), `"D"` (daily)

### Order Management Methods

#### `place_bracket_order(...)`
Places a bracket order with entry, target, and stop loss.

**Parameters:**
- `tradingsymbol` (str): Trading symbol
- `exchange` (str): Exchange
- `transaction_type` (str): "BUY" or "SELL"
- `quantity` (int): Order quantity
- `entry_price` (float): Entry price
- `target_price` (float): Target price
- `stop_loss_price` (float): Stop loss price
- `trailing_jump` (float): Trailing jump value

**Returns:** Order ID string

#### `get_super_orders()`
Retrieves all super orders with current status.

**Returns:** List of order dictionaries

### Error Handling

```python
from broker import get_broker

try:
    broker = get_broker()

    # Operations with error handling
    quote = broker.get_live_quote("INVALID_SYMBOL")
    if not quote:
        print("Symbol not found or error occurred")

except Exception as e:
    print(f"Broker initialization failed: {e}")
```

## 🔍 Troubleshooting

### Common Issues

#### 1. Authentication Errors
```
Error: Client ID or access token not available
```
**Solution:** Ensure `.env` file exists with correct credentials

#### 2. Symbol Not Found
```
Error: Could not find security ID for SYMBOL
```
**Solution:** Verify symbol name (use NSE format, e.g., "TCS", "RELIANCE")

#### 3. Import Errors
```
Error: cannot import name 'MarketFeed'
```
**Solution:** Ensure `dhanhq` package is installed: `pip install dhanhq`

#### 4. Streaming Not Working
```
No data received in streaming
```
**Solution:** Check internet connection and market hours

### Debug Mode

Enable detailed logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📄 Dependencies

- `dhanhq`: Native DhanHQ API client for WebSocket streaming
- `pandas`: Data manipulation for historical data processing
- `python-dotenv`: Secure credential management
- `asyncio`: Asynchronous operations for real-time streaming

## 🤝 Contributing

For contributions or issues, please refer to the main project repository.

---

**Note:** This module requires valid Dhan trading account credentials and API access. Ensure compliance with Dhan's terms of service and trading regulations.
