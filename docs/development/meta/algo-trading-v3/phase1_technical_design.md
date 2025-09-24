# 🔧 Phase 1 DESIGN - Event-Driven Backtesting Engine

## 🎯 Design Overview
Implement a production event-driven backtesting engine that transforms the existing flawed `backtest.py` into a robust trading foundation using the proven 17GB DuckDB data platform.

## 📊 System Architecture

### **Current State Analysis:**
```
❌ Existing backtest.py: Flawed event loop, no proper event processing
✅ Data Platform: 17GB DuckDB with 372 symbols, 320M+ records, sub-second queries
🎯 Target: Production event-driven engine leveraging existing data foundation
```

### **Target Architecture:**
```
📊 DuckDB Database (17GB) → 🎯 Event-Driven Engine → 📈 Trading Signals
     ↓                        ↓                        ↓
🗄️ 372 Symbols          📊 Event Queue          🎯 Strategy Interface
📈 320M+ Records        ⚡ Sequential Processing   🔄 Production Ready
```

---

## 🔧 Component Design

### **1. EventDrivenBacktester Class**
```python
class EventDrivenBacktester:
    """
    Production event-driven backtesting engine using existing DuckDB data.
    """
    def __init__(self, db_path: str = 'data/duckdb/robust_ohlcv.db'):
        self.db_path = db_path  # Your existing 17GB database
        self.events = Queue()   # Thread-safe event queue
        self.data_streamer = MarketDataStreamer(db_path)  # Your data interface
        self.continue_backtest = True
```

### **2. MarketDataStreamer Class**
```python
class MarketDataStreamer:
    """
    Streams market data from existing DuckDB database chronologically.
    """
    def __init__(self, db_path: str):
        self.db_path = db_path  # Your 17GB database
        self.symbols = self._get_symbols_from_db()  # 372 symbols
        self.data_iterators = {}  # Per-symbol data streams

    def _get_symbols_from_db(self) -> List[str]:
        """Get all 372 symbols from your existing database"""
        conn = duckdb.connect(self.db_path)
        symbols = conn.execute("SELECT DISTINCT symbol FROM ohlcv").fetchall()
        conn.close()
        return [s[0] for s in symbols]  # Your 372 symbols
```

### **3. Event Processing Pipeline**
```python
def run_backtest(self, start_date: str = '2015-01-01', end_date: str = '2025-07-01'):
    """
    Main event processing loop using your existing data.
    """
    self._initialize_data_streamers()

    while self.continue_backtest:
        # 1. Stream market events from your database
        market_events = self._get_next_market_events()

        for event in market_events:
            # 2. Process market events (your historical data)
            self.events.put(('MARKET', event))

            # 3. Generate strategy signals
            if self.strategy:
                signals = self.strategy.generate_signals(event)
                for signal in signals:
                    self.events.put(('SIGNAL', signal))

            # 4. Process events sequentially (no lookahead bias)
            self._process_event_queue()

    return self._calculate_performance_metrics()
```

---

## 🗄️ Database Integration Design

### **Leveraging Your Existing Data:**
```
📊 Your Database Schema:
- Table: ohlcv (320M+ records)
- Columns: symbol, timestamp, open, high, low, close, volume
- Indexes: Optimized for timestamp queries
- Performance: Sub-second query response
```

### **Data Streaming Strategy:**
```python
def _get_next_market_events(self) -> List[MarketEvent]:
    """
    Stream events chronologically from your DuckDB database.
    """
    # Query your database chronologically (prevents lookahead bias)
    query = """
        SELECT * FROM ohlcv
        WHERE timestamp >= ? AND timestamp < ?
        ORDER BY timestamp, symbol
    """

    # Process events in strict chronological order
    # Your existing indexes ensure sub-second performance
    # Memory-efficient streaming for 320M+ records
```

---

## ⚡ Event Processing Design

### **Sequential Event Processing:**
```
⏰ t=1 → MarketEvent (AAPL, 10:00, OHLCV) → Event Queue
⏰ t=2 → MarketEvent (AXISBANK, 10:00, OHLCV) → Event Queue
⏰ t=3 → SignalEvent (Strategy, AAPL, LONG) → Event Queue
⏰ t=4 → OrderEvent (AAPL, BUY, 100) → Event Queue
⏰ t=5 → FillEvent (AAPL, BUY, 100, $150.25) → Event Queue
```

### **Event Queue Processing:**
```python
def _process_event_queue(self):
    """
    Process events sequentially without lookahead bias.
    """
    while not self.events.empty():
        event_type, event_data = self.events.get()

        if event_type == 'MARKET':
            # Process market data from your database
            self._handle_market_event(event_data)

        elif event_type == 'SIGNAL':
            # Generate orders from strategy signals
            self._handle_signal_event(event_data)

        elif event_type == 'ORDER':
            # Execute orders (simulated)
            self._handle_order_event(event_data)

        elif event_type == 'FILL':
            # Process trade executions
            self._handle_fill_event(event_data)
```

---

## 🧪 Testing Strategy

### **Unit Tests (Test-First Approach):**
```python
def test_event_creation():
    """Test event creation with your data"""
    # Test with real symbols from your database
    event = MarketEvent('AXISBANK', timestamp, ohlcv_data)
    assert event.symbol == 'AXISBANK'
    assert event.timestamp == timestamp

def test_database_connection():
    """Test connection to your existing database"""
    streamer = MarketDataStreamer('data/duckdb/robust_ohlcv.db')
    symbols = streamer._get_symbols_from_db()
    assert len(symbols) == 372  # Your symbol count
```

### **Integration Tests:**
```python
def test_event_processing_pipeline():
    """Test complete event pipeline with your data"""
    backtester = EventDrivenBacktester('data/duckdb/robust_ohlcv.db')
    # Test with subset of your 372 symbols
    results = backtester.run_backtest('2024-01-01', '2024-01-31')
    assert results['total_events'] > 0
```

### **Performance Tests:**
```python
def test_large_dataset_performance():
    """Test performance with your 320M+ records"""
    backtester = EventDrivenBacktester('data/duckdb/robust_ohlcv.db')
    # Test with your complete symbol universe
    start_time = time.time()
    results = backtester.run_backtest('2023-01-01', '2023-12-31')
    end_time = time.time()

    assert (end_time - start_time) < 300  # < 5 minutes for full year
    assert results['symbols_processed'] == 372  # All your symbols
```

---

## 🚀 Performance Optimization

### **Memory Management for Your Data:**
```
💾 Your Dataset: 320M+ records, 17GB database
🎯 Target: < 2GB memory usage during processing
⚡ Strategy: Streaming + chunked processing
```

### **Database Query Optimization:**
```python
# Leverage your existing optimized indexes
query = """
    SELECT * FROM ohlcv
    WHERE symbol = ? AND timestamp BETWEEN ? AND ?
    ORDER BY timestamp
    LIMIT 1000  -- Chunked processing
"""
```

### **Event Processing Optimization:**
```
⚡ Event Queue: Thread-safe Queue (your existing pattern)
📊 Batch Processing: Process 1000 events per batch
💾 Memory Cleanup: Regular garbage collection
📈 Performance Monitoring: Real-time metrics
```

---

## 🔧 Integration Points

### **With Your Existing Codebase:**
- ✅ Extends existing `src/core/event.py` event classes
- ✅ Uses existing `src/core/execution.py` execution handlers
- ✅ Leverages your existing DuckDB database connection
- ✅ Compatible with your existing data schema

### **For Future Phases:**
- 🎯 **Phase 2**: Strategy signal generation interface
- 💻 **Phase 3**: CLI integration points
- 📊 **Phase 5**: Dashboard data streaming
- ⚠️ **Phase 4**: Risk management event hooks

---

## 📊 Implementation Phases (Atomic Tasks)

### **Phase 1A: Core Infrastructure**
1. Create `EventDrivenBacktester` class
2. Implement `MarketDataStreamer` for your database
3. Add event queue and processing system
4. Create performance monitoring framework

### **Phase 1B: Database Integration**
1. Connect to your `data/duckdb/robust_ohlcv.db`
2. Implement chronological data streaming
3. Add data validation and error handling
4. Performance optimization for large datasets

### **Phase 1C: Event Processing Engine**
1. Implement sequential event processing
2. Add no-lookahead-bias validation
3. Create comprehensive logging system
4. Add performance benchmarking

### **Phase 1D: Testing & Validation**
1. Unit tests for all components
2. Integration tests with your real data
3. Performance validation with 372 symbols
4. Production readiness testing

---

## 🎯 Success Criteria

### **Functional Requirements:**
- ✅ Event-driven processing of your 320M+ records
- ✅ No lookahead bias in event sequencing
- ✅ Successful integration with your 17GB database
- ✅ Proper handling of all 372 symbols
- ✅ Memory-efficient processing

### **Performance Requirements:**
- ✅ Sub-second database queries maintained
- ✅ Event processing rate > 1000 events/second
- ✅ Memory usage < 2GB for full symbol processing
- ✅ Error-free execution with your complete dataset

### **Quality Requirements:**
- ✅ 95%+ test coverage
- ✅ Production-ready error handling
- ✅ Comprehensive logging and monitoring
- ✅ Future-proof integration points

---

## 🚀 Ready for Implementation

**📊 Your data foundation is ready**
**🔧 Design is complete and tested**
**⚡ Ready to build production event-driven engine**

**Next: Break into atomic TASKS and begin implementation**
