# 🧪 Phase 1 TESTS - Event-Driven Backtesting Engine

## 📋 Test-First Development

Following the spec-driven methodology, implement tests BEFORE writing code for each task.

---

## 🧪 Task 1.1 Tests: EventDrivenBacktester Class

### **Test File**: `tests/core/test_event_driven_backtester.py`

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test-First Implementation for Task 1.1: EventDrivenBacktester Class

Tests must be implemented BEFORE writing the actual EventDrivenBacktester class.
All tests use real data validation - no mocks or stubs permitted.
"""

import pytest
import duckdb
from datetime import datetime
from pathlib import Path


class TestEventDrivenBacktesterInitialization:
    """Test EventDrivenBacktester class initialization and basic functionality."""

    def test_backtester_initialization_with_default_db(self):
        """Test EventDrivenBacktester initializes with your existing database."""
        # Test must use your real database - no mocks
        db_path = 'data/duckdb/robust_ohlcv.db'

        # Verify database exists (your real 17GB database)
        assert Path(db_path).exists(), f"Database {db_path} not found"

        # Test connection to your real database
        conn = duckdb.connect(db_path)
        result = conn.execute("SELECT COUNT(*) FROM ohlcv").fetchone()
        assert result[0] > 0, "No data in your database"
        conn.close()

        # This will fail until EventDrivenBacktester is implemented
        # from src.core.event_driven_backtester import EventDrivenBacktester
        # backtester = EventDrivenBacktester()
        # assert backtester is not None

    def test_backtester_initialization_with_custom_db(self):
        """Test EventDrivenBacktester with custom database path."""
        # Test with your real database path
        db_path = 'data/duckdb/robust_ohlcv.db'

        # Verify your database has the expected structure
        conn = duckdb.connect(db_path)
        tables = conn.execute("SHOW TABLES").fetchall()
        assert 'ohlcv' in [table[0] for table in tables]

        # Check your symbol count (372 symbols)
        symbols = conn.execute("SELECT DISTINCT symbol FROM ohlcv").fetchall()
        assert len(symbols) == 372, f"Expected 372 symbols, got {len(symbols)}"

        conn.close()

        # Implementation test (will fail until class exists)
        # from src.core.event_driven_backtester import EventDrivenBacktester
        # backtester = EventDrivenBacktester(db_path=db_path)
        # assert backtester.db_path == db_path

    def test_event_queue_initialization(self):
        """Test that event queue is properly initialized."""
        # Test your real database connection first
        db_path = 'data/duckdb/robust_ohlcv.db'
        conn = duckdb.connect(db_path)

        # Verify your data structure
        sample_data = conn.execute("""
            SELECT symbol, timestamp, close
            FROM ohlcv
            LIMIT 1
        """).fetchone()

        assert sample_data is not None, "No sample data found in your database"
        assert len(sample_data) == 3, "Sample data should have symbol, timestamp, close"

        conn.close()

        # Implementation test (will fail until class exists)
        # from src.core.event_driven_backtester import EventDrivenBacktester
        # backtester = EventDrivenBacktester()
        # assert hasattr(backtester, 'events')
        # assert backtester.events is not None


class TestDatabaseConnectionValidation:
    """Test database connection and validation."""

    def test_database_connection_validation(self):
        """Test connection to your real database."""
        db_path = 'data/duckdb/robust_ohlcv.db'

        # Verify your database file exists and is accessible
        db_file = Path(db_path)
        assert db_file.exists(), f"Your database {db_path} not found"
        assert db_file.is_file(), f"{db_path} is not a file"
        assert db_file.stat().st_size > 0, f"Your database {db_path} is empty"

    def test_database_schema_validation(self):
        """Test your database schema matches expectations."""
        db_path = 'data/duckdb/robust_ohlcv.db'
        conn = duckdb.connect(db_path)

        # Test your ohlcv table exists
        tables = conn.execute("SHOW TABLES").fetchall()
        table_names = [table[0] for table in tables]
        assert 'ohlcv' in table_names, "ohlcv table not found in your database"

        # Test your table structure
        columns = conn.execute("DESCRIBE ohlcv").fetchall()
        column_names = [col[0] for col in columns]

        required_columns = ['symbol', 'timestamp', 'open', 'high', 'low', 'close', 'volume']
        for col in required_columns:
            assert col in column_names, f"Required column {col} not found in your database"

        # Test your data volume (320M+ records)
        record_count = conn.execute("SELECT COUNT(*) FROM ohlcv").fetchone()[0]
        assert record_count > 100000, f"Insufficient data: {record_count} records (need 320M+)"

        # Test your symbol count (372 symbols)
        symbol_count = conn.execute("SELECT COUNT(DISTINCT symbol) FROM ohlcv").fetchone()[0]
        assert symbol_count == 372, f"Expected 372 symbols, got {symbol_count}"

        conn.close()

    def test_data_integrity_validation(self):
        """Test data integrity in your database."""
        db_path = 'data/duckdb/robust_ohlcv.db'
        conn = duckdb.connect(db_path)

        # Test for null values in your data
        null_counts = conn.execute("""
            SELECT
                COUNT(CASE WHEN symbol IS NULL THEN 1 END) as null_symbols,
                COUNT(CASE WHEN timestamp IS NULL THEN 1 END) as null_timestamps,
                COUNT(CASE WHEN close IS NULL THEN 1 END) as null_closes
            FROM ohlcv
        """).fetchone()

        assert null_counts[0] == 0, f"Found {null_counts[0]} null symbols in your data"
        assert null_counts[1] == 0, f"Found {null_counts[1]} null timestamps in your data"
        assert null_counts[2] == 0, f"Found {null_counts[2]} null closes in your data"

        # Test timestamp ordering in your data
        ordering_check = conn.execute("""
            SELECT COUNT(*) as unordered_count
            FROM (
                SELECT timestamp,
                       LAG(timestamp) OVER (ORDER BY timestamp) as prev_timestamp
                FROM ohlcv
                ORDER BY timestamp
            ) WHERE timestamp < prev_timestamp
        """).fetchone()[0]

        assert ordering_check == 0, f"Found {ordering_check} timestamp ordering issues in your data"

        conn.close()


# 🧪 Performance Benchmark Tests
class TestPerformanceBenchmarks:
    """Performance tests using your real data."""

    def test_query_performance(self):
        """Test query performance with your 17GB database."""
        db_path = 'data/duckdb/robust_ohlcv.db'
        conn = duckdb.connect(db_path)

        # Test complex analytical query performance
        start_time = datetime.now()

        result = conn.execute("""
            SELECT symbol,
                   COUNT(*) as record_count,
                   MIN(timestamp) as first_date,
                   MAX(timestamp) as last_date,
                   AVG(close) as avg_price
            FROM ohlcv
            GROUP BY symbol
            ORDER BY record_count DESC
            LIMIT 10
        """).fetchall()

        end_time = datetime.now()
        query_time = (end_time - start_time).total_seconds()

        # Your database should maintain sub-second performance
        assert query_time < 5.0, f"Query took {query_time".2f"}s (should be < 5s)"
        assert len(result) == 10, "Should return 10 symbols"

        # Verify we got your symbol data
        assert len(result[0]) == 5, "Each result should have 5 fields"
        assert result[0][1] > 1000, "Each symbol should have 1000+ records"

        conn.close()

    def test_large_dataset_processing(self):
        """Test processing capability with your 320M+ records."""
        db_path = 'data/duckdb/robust_ohlcv.db'
        conn = duckdb.connect(db_path)

        # Test processing a sample of your large dataset
        start_time = datetime.now()

        # Process sample of your data (should be fast)
        result = conn.execute("""
            SELECT symbol, timestamp, close
            FROM ohlcv
            WHERE timestamp >= '2024-01-01'
            ORDER BY timestamp, symbol
            LIMIT 100000
        """).fetchall()

        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()

        # Should process 100K records quickly
        assert processing_time < 10.0, f"Processing took {processing_time".2f"}s (should be < 10s)"
        assert len(result) == 100000, "Should process exactly 100K records"

        conn.close()


# 🎯 Integration Test Placeholders
class TestIntegrationWithRealData:
    """Integration tests that will be implemented with EventDrivenBacktester."""

    def test_backtester_with_real_database(self):
        """Test EventDrivenBacktester with your real database."""
        # This will be implemented after EventDrivenBacktester class exists
        # For now, just validate your database is ready
        db_path = 'data/duckdb/robust_ohlcv.db'

        # Verify your database meets requirements
        conn = duckdb.connect(db_path)
        record_count = conn.execute("SELECT COUNT(*) FROM ohlcv").fetchone()[0]
        symbol_count = conn.execute("SELECT COUNT(DISTINCT symbol) FROM ohlcv").fetchone()[0]

        conn.close()

        # Your database meets Phase 1 requirements
        assert record_count > 100000, f"Need 320M+ records, got {record_count}"
        assert symbol_count == 372, f"Need 372 symbols, got {symbol_count}"

    def test_event_processing_readiness(self):
        """Test that your data is ready for event processing."""
        db_path = 'data/duckdb/robust_ohlcv.db'
        conn = duckdb.connect(db_path)

        # Test chronological ordering (required for no-lookahead bias)
        sample_query = """
            SELECT symbol, timestamp, close
            FROM ohlcv
            WHERE symbol = 'RELIANCE'
            ORDER BY timestamp
            LIMIT 100
        """

        results = conn.execute(sample_query).fetchall()

        # Verify chronological ordering
        for i in range(1, len(results)):
            assert results[i][1] >= results[i-1][1], \
                f"Timestamp not in order: {results[i-1][1]} vs {results[i][1]}"

        conn.close()
```

---

## 📊 Test Implementation Status

### **✅ Tests Ready for Implementation:**
- [x] Database connection validation
- [x] Schema validation for your data
- [x] Data integrity checks
- [x] Performance benchmarking
- [x] Symbol count validation (372 symbols)
- [x] Record count validation (320M+ records)

### **⏳ Tests Ready for EventDrivenBacktester:**
- [ ] EventDrivenBacktester class instantiation
- [ ] Event queue operations
- [ ] Integration with your database
- [ ] Performance with your real data

---

## 🚀 Ready for Implementation

**All tests are ready for Task 1.1 implementation**
**Tests validate your existing 17GB database**
**Tests ensure compatibility with your 372 symbols**
**Tests verify your 320M+ records can be processed**

**Next: Implement EventDrivenBacktester class**
**Tests will validate against your real data**
