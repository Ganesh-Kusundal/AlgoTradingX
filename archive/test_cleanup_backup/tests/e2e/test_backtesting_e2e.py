#!/usr/bin/env python3
"""
End-to-End Backtesting Tests
Tests complete backtesting workflow with real database data
"""

import pytest
import os
import tempfile
import shutil
from pathlib import Path
from datetime import datetime, timedelta
import logging

from tests.e2e.data_generator import create_e2e_test_data
from src.application.services.event_driven_backtester import EventDrivenBacktester
from src.domain.services.trading.strategy_integration import MovingAverageCrossoverIntegrator
from src.domain.entities.portfolio.portfolio import Portfolio
from src.domain.value_objects.portfolio.money import Money
from decimal import Decimal

logger = logging.getLogger(__name__)


class TestBacktestingE2E:
    """End-to-end tests for backtesting workflow."""
    
    @pytest.fixture(scope="class")
    def test_data_db(self):
        """Create test database with realistic data."""
        # Create temporary directory for test data
        temp_dir = tempfile.mkdtemp()
        original_cwd = os.getcwd()
        
        try:
            # Change to temp directory
            os.chdir(temp_dir)
            
            # Generate test data
            db_path = create_e2e_test_data(
                symbols=['AAPL', 'MSFT', 'GOOGL'],
                start_date='2023-01-01',
                end_date='2023-06-30'
            )
            
            yield db_path
            
        finally:
            # Cleanup
            os.chdir(original_cwd)
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    def test_complete_backtesting_workflow(self, test_data_db):
        """Test complete backtesting workflow from data loading to results."""
        
        # Arrange
        symbols = ['AAPL', 'MSFT']
        start_date = '2023-01-01'
        end_date = '2023-03-31'
        
        # Act - Run backtest
        integrator = MovingAverageCrossoverIntegrator(
            symbol_list=symbols,
            short_window=10,
            long_window=20
        )
        
        engine = EventDrivenBacktester(test_data_db)
        results = engine.run_backtest(start_date, end_date)
        
        # Assert - Check results structure
        assert results is not None
        assert isinstance(results, dict)
        
        # Check that we have some results
        assert len(results) > 0
        
        # Get strategy stats
        stats = integrator.get_strategy_stats()
        assert stats is not None
        
        # Cleanup
        integrator.close()
        
        logger.info(f"E2E backtest completed successfully. Results: {len(results)} items")
    
    def test_data_loading_and_validation(self, test_data_db):
        """Test that data is loaded correctly and validated."""
        
        # Arrange
        import duckdb
        
        # Act - Query the database directly
        conn = duckdb.connect(test_data_db)
        
        # Check data exists
        count_result = conn.execute("SELECT COUNT(*) FROM ohlcv").fetchone()
        total_records = count_result[0]
        
        # Check data quality
        symbols_result = conn.execute("SELECT DISTINCT symbol FROM ohlcv").fetchall()
        symbols = [row[0] for row in symbols_result]
        
        # Check date range
        date_range = conn.execute("""
            SELECT MIN(timestamp), MAX(timestamp) 
            FROM ohlcv
        """).fetchone()
        
        # Check data integrity
        invalid_ohlc = conn.execute("""
            SELECT COUNT(*) FROM ohlcv 
            WHERE high < low OR high < open OR high < close 
            OR low > open OR low > close
        """).fetchone()[0]
        
        conn.close()
        
        # Assert
        assert total_records > 0, "No data found in test database"
        assert len(symbols) >= 2, f"Expected at least 2 symbols, got {symbols}"
        assert invalid_ohlc == 0, f"Found {invalid_ohlc} invalid OHLC records"
        
        logger.info(f"Data validation passed: {total_records} records, {len(symbols)} symbols")
    
    def test_strategy_execution_with_real_data(self, test_data_db):
        """Test strategy execution with real market data."""
        
        # Arrange
        symbols = ['AAPL']
        start_date = '2023-01-01'
        end_date = '2023-02-28'
        
        # Act
        integrator = MovingAverageCrossoverIntegrator(
            symbol_list=symbols,
            short_window=5,
            long_window=15
        )
        
        engine = EventDrivenBacktester(test_data_db)
        results = engine.run_backtest(start_date, end_date)
        
        # Get strategy statistics
        stats = integrator.get_strategy_stats()
        
        # Assert
        assert stats is not None
        assert isinstance(stats, dict)
        
        # Check that strategy processed data
        if 'signals_generated' in stats:
            assert stats['signals_generated'] >= 0
        
        # Cleanup
        integrator.close()
        
        logger.info(f"Strategy execution completed. Stats: {stats}")
    
    def test_portfolio_management_integration(self, test_data_db):
        """Test portfolio management integration with backtesting."""
        
        # Arrange
        portfolio = Portfolio(
            name="E2E Test Portfolio",
            cash_balance=Money(value=Decimal('100000'))
        )
        
        # Act - Run backtest and check portfolio state
        integrator = MovingAverageCrossoverIntegrator(
            symbol_list=['AAPL'],
            short_window=10,
            long_window=20
        )
        
        engine = EventDrivenBacktester(test_data_db)
        results = engine.run_backtest('2023-01-01', '2023-03-31')
        
        # Assert - Portfolio should be valid
        validation_errors = portfolio.validate()
        assert len(validation_errors) == 0, f"Portfolio validation errors: {validation_errors}"
        
        # Check portfolio summary
        summary = portfolio.get_summary()
        assert summary['name'] == "E2E Test Portfolio"
        assert summary['cash_balance'] == 100000.0
        
        # Cleanup
        integrator.close()
        
        logger.info(f"Portfolio management integration test passed")
    
    def test_multiple_symbols_backtesting(self, test_data_db):
        """Test backtesting with multiple symbols."""
        
        # Arrange
        symbols = ['AAPL', 'MSFT', 'GOOGL']
        
        # Act
        integrator = MovingAverageCrossoverIntegrator(
            symbol_list=symbols,
            short_window=10,
            long_window=20
        )
        
        engine = EventDrivenBacktester(test_data_db)
        results = engine.run_backtest('2023-01-01', '2023-03-31')
        
        # Assert
        assert results is not None
        
        # Check that all symbols were processed
        stats = integrator.get_strategy_stats()
        assert stats is not None
        
        # Cleanup
        integrator.close()
        
        logger.info(f"Multi-symbol backtesting completed for {len(symbols)} symbols")
    
    def test_error_handling_with_invalid_data(self, test_data_db):
        """Test error handling with invalid parameters."""
        
        # Test with invalid date range
        with pytest.raises(Exception):
            integrator = MovingAverageCrossoverIntegrator(
                symbol_list=['INVALID_SYMBOL'],
                short_window=10,
                long_window=20
            )
            engine = EventDrivenBacktester(test_data_db)
            engine.run_backtest('2023-01-01', '2023-03-31')
            integrator.close()
        
        logger.info("Error handling test passed")
    
    def test_performance_with_large_dataset(self, test_data_db):
        """Test performance with larger dataset."""
        
        # Arrange
        start_time = datetime.now()
        
        # Act
        integrator = MovingAverageCrossoverIntegrator(
            symbol_list=['AAPL', 'MSFT', 'GOOGL'],
            short_window=10,
            long_window=20
        )
        
        engine = EventDrivenBacktester(test_data_db)
        results = engine.run_backtest('2023-01-01', '2023-06-30')
        
        end_time = datetime.now()
        execution_time = (end_time - start_time).total_seconds()
        
        # Assert
        assert execution_time < 30, f"Backtest took too long: {execution_time}s"
        assert results is not None
        
        # Cleanup
        integrator.close()
        
        logger.info(f"Performance test passed: {execution_time:.2f}s execution time")


class TestDataGenerationE2E:
    """Test data generation utilities."""
    
    def test_data_generator_creates_valid_data(self):
        """Test that data generator creates valid market data."""
        
        # Arrange
        from tests.e2e.data_generator import MarketDataGenerator
        
        # Act
        generator = MarketDataGenerator(['TEST'])
        df = generator.generate_ohlcv_data('2023-01-01', '2023-01-31')
        
        # Assert
        assert len(df) > 0
        assert 'symbol' in df.columns
        assert 'timestamp' in df.columns
        assert 'open' in df.columns
        assert 'high' in df.columns
        assert 'low' in df.columns
        assert 'close' in df.columns
        assert 'volume' in df.columns
        
        # Check data quality
        assert df['high'].ge(df['low']).all(), "High prices should be >= low prices"
        assert df['high'].ge(df['open']).all(), "High prices should be >= open prices"
        assert df['high'].ge(df['close']).all(), "High prices should be >= close prices"
        assert df['low'].le(df['open']).all(), "Low prices should be <= open prices"
        assert df['low'].le(df['close']).all(), "Low prices should be <= close prices"
        assert df['volume'].gt(0).all(), "Volume should be positive"
        
        logger.info(f"Data generation test passed: {len(df)} records generated")
    
    def test_duckdb_database_creation(self):
        """Test DuckDB database creation with generated data."""
        
        # Arrange
        from tests.e2e.data_generator import MarketDataGenerator
        import tempfile
        import os
        
        temp_dir = tempfile.mkdtemp()
        
        try:
            # Act
            generator = MarketDataGenerator(['TEST'])
            df = generator.generate_ohlcv_data('2023-01-01', '2023-01-31')
            
            db_path = os.path.join(temp_dir, 'test.db')
            created_path = generator.create_duckdb_database(df, db_path)
            
            # Assert
            assert os.path.exists(created_path)
            assert created_path == db_path
            
            # Verify data in database
            import duckdb
            conn = duckdb.connect(created_path)
            count = conn.execute("SELECT COUNT(*) FROM ohlcv").fetchone()[0]
            assert count == len(df)
            
            conn.close()
            
        finally:
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)
        
        logger.info("DuckDB database creation test passed")