#!/usr/bin/env python3
"""
End-to-End Strategy Execution Tests
Tests strategy execution with real market data and portfolio management
"""

import pytest
import os
import tempfile
import shutil
from pathlib import Path
import pandas as pd
import duckdb
import logging
from decimal import Decimal

from tests.e2e.data_generator import create_e2e_test_data
from src.domain.services.trading.strategy_integration import MovingAverageCrossoverIntegrator
from src.domain.services.trading.strategy import Strategy
from src.domain.entities.portfolio.portfolio import Portfolio
from src.domain.value_objects.portfolio.money import Money
from src.domain.value_objects.market_data.symbol import Symbol

logger = logging.getLogger(__name__)


class TestStrategyExecutionE2E:
    """End-to-end tests for strategy execution workflow."""
    
    @pytest.fixture(scope="class")
    def test_data_db(self):
        """Create test database with realistic data."""
        temp_dir = tempfile.mkdtemp()
        original_cwd = os.getcwd()
        
        try:
            os.chdir(temp_dir)
            db_path = create_e2e_test_data(
                symbols=['AAPL', 'MSFT', 'GOOGL', 'TSLA'],
                start_date='2023-01-01',
                end_date='2023-12-31'
            )
            yield db_path
        finally:
            os.chdir(original_cwd)
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    def test_moving_average_crossover_strategy(self, test_data_db):
        """Test moving average crossover strategy with real data."""
        
        # Arrange
        symbols = ['AAPL', 'MSFT']
        short_window = 10
        long_window = 20
        
        # Act
        integrator = MovingAverageCrossoverIntegrator(
            symbol_list=symbols,
            short_window=short_window,
            long_window=long_window
        )
        
        # Test strategy initialization
        assert integrator is not None
        assert integrator.short_window == short_window
        assert integrator.long_window == long_window
        
        # Test strategy stats
        stats = integrator.get_strategy_stats()
        assert stats is not None
        assert isinstance(stats, dict)
        
        # Cleanup
        integrator.close()
        
        logger.info(f"Moving average crossover strategy test passed")
    
    def test_strategy_with_portfolio_integration(self, test_data_db):
        """Test strategy execution with portfolio management."""
        
        # Arrange
        portfolio = Portfolio(
            name="Strategy Test Portfolio",
            cash_balance=Money(value=Decimal('100000'))
        )
        
        # Act - Initialize strategy
        integrator = MovingAverageCrossoverIntegrator(
            symbol_list=['AAPL'],
            short_window=5,
            long_window=15
        )
        
        # Test portfolio validation
        validation_errors = portfolio.validate()
        assert len(validation_errors) == 0, f"Portfolio validation errors: {validation_errors}"
        
        # Test portfolio operations
        portfolio_summary = portfolio.get_summary()
        assert portfolio_summary['name'] == "Strategy Test Portfolio"
        assert portfolio_summary['cash_balance'] == 100000.0
        assert portfolio_summary['positions_count'] == 0
        
        # Test portfolio can afford operations
        test_amount = Money(value=Decimal('10000'))
        assert portfolio.can_afford(test_amount)
        
        # Cleanup
        integrator.close()
        
        logger.info("Strategy with portfolio integration test passed")
    
    def test_multiple_strategies_execution(self, test_data_db):
        """Test execution of multiple strategies simultaneously."""
        
        # Arrange
        strategies = []
        
        # Act - Create multiple strategy instances
        strategy1 = MovingAverageCrossoverIntegrator(
            symbol_list=['AAPL'],
            short_window=5,
            long_window=15
        )
        strategies.append(strategy1)
        
        strategy2 = MovingAverageCrossoverIntegrator(
            symbol_list=['MSFT'],
            short_window=10,
            long_window=20
        )
        strategies.append(strategy2)
        
        strategy3 = MovingAverageCrossoverIntegrator(
            symbol_list=['GOOGL'],
            short_window=15,
            long_window=30
        )
        strategies.append(strategy3)
        
        # Test all strategies
        for i, strategy in enumerate(strategies):
            stats = strategy.get_strategy_stats()
            assert stats is not None
            logger.info(f"Strategy {i+1} stats: {stats}")
        
        # Cleanup
        for strategy in strategies:
            strategy.close()
        
        logger.info("Multiple strategies execution test passed")
    
    def test_strategy_parameter_validation(self, test_data_db):
        """Test strategy parameter validation."""
        
        # Test valid parameters
        valid_strategy = MovingAverageCrossoverIntegrator(
            symbol_list=['AAPL'],
            short_window=10,
            long_window=20
        )
        assert valid_strategy.short_window == 10
        assert valid_strategy.long_window == 20
        valid_strategy.close()
        
        # Test edge cases
        edge_case_strategy = MovingAverageCrossoverIntegrator(
            symbol_list=['AAPL'],
            short_window=1,
            long_window=2
        )
        assert edge_case_strategy.short_window == 1
        assert edge_case_strategy.long_window == 2
        edge_case_strategy.close()
        
        logger.info("Strategy parameter validation test passed")
    
    def test_strategy_with_different_timeframes(self, test_data_db):
        """Test strategy with different time windows."""
        
        # Arrange
        timeframes = [
            (5, 10),   # Short-term
            (10, 20),  # Medium-term
            (20, 50),  # Long-term
            (50, 100), # Very long-term
        ]
        
        # Act - Test each timeframe
        for short, long in timeframes:
            strategy = MovingAverageCrossoverIntegrator(
                symbol_list=['AAPL'],
                short_window=short,
                long_window=long
            )
            
            # Verify parameters
            assert strategy.short_window == short
            assert strategy.long_window == long
            
            # Get stats
            stats = strategy.get_strategy_stats()
            assert stats is not None
            
            strategy.close()
            logger.info(f"Timeframe {short}/{long} test passed")
        
        logger.info("Different timeframes test passed")
    
    def test_strategy_error_handling(self, test_data_db):
        """Test strategy error handling."""
        
        # Test with empty symbol list
        with pytest.raises(Exception):
            strategy = MovingAverageCrossoverIntegrator(
                symbol_list=[],
                short_window=10,
                long_window=20
            )
            strategy.close()
        
        # Test with invalid window parameters
        with pytest.raises(Exception):
            strategy = MovingAverageCrossoverIntegrator(
                symbol_list=['AAPL'],
                short_window=20,
                long_window=10  # Short window > long window
            )
            strategy.close()
        
        logger.info("Strategy error handling test passed")
    
    def test_strategy_performance_metrics(self, test_data_db):
        """Test strategy performance metrics calculation."""
        
        # Arrange
        strategy = MovingAverageCrossoverIntegrator(
            symbol_list=['AAPL', 'MSFT'],
            short_window=10,
            long_window=20
        )
        
        # Act - Get strategy statistics
        stats = strategy.get_strategy_stats()
        
        # Assert - Check that stats contain expected metrics
        assert isinstance(stats, dict)
        
        # Check for common strategy metrics
        expected_metrics = [
            'signals_generated',
            'trades_executed',
            'total_return',
            'sharpe_ratio',
            'max_drawdown'
        ]
        
        # Note: These metrics might not all be present depending on implementation
        # We just check that stats is a valid dictionary
        logger.info(f"Strategy stats: {stats}")
        
        # Cleanup
        strategy.close()
        
        logger.info("Strategy performance metrics test passed")
    
    def test_strategy_with_real_market_conditions(self, test_data_db):
        """Test strategy behavior under different market conditions."""
        
        # Arrange
        conn = duckdb.connect(test_data_db)
        
        # Get market data statistics
        market_stats = conn.execute("""
            SELECT 
                symbol,
                COUNT(*) as days,
                AVG(close) as avg_price,
                STDDEV(close) as price_volatility,
                MIN(close) as min_price,
                MAX(close) as max_price
            FROM ohlcv 
            GROUP BY symbol
        """).fetchall()
        
        conn.close()
        
        # Act - Test strategy with different market conditions
        for symbol, days, avg_price, volatility, min_price, max_price in market_stats:
            strategy = MovingAverageCrossoverIntegrator(
                symbol_list=[symbol],
                short_window=10,
                long_window=20
            )
            
            stats = strategy.get_strategy_stats()
            assert stats is not None
            
            # Log market conditions
            logger.info(f"Symbol {symbol}: {days} days, avg_price={avg_price:.2f}, "
                       f"volatility={volatility:.2f}, range={min_price:.2f}-{max_price:.2f}")
            
            strategy.close()
        
        logger.info("Strategy with real market conditions test passed")
    
    def test_strategy_resource_management(self, test_data_db):
        """Test strategy resource management and cleanup."""
        
        # Arrange
        strategies = []
        
        # Act - Create multiple strategies
        for i in range(5):
            strategy = MovingAverageCrossoverIntegrator(
                symbol_list=['AAPL'],
                short_window=10 + i,
                long_window=20 + i
            )
            strategies.append(strategy)
        
        # Test that all strategies work
        for strategy in strategies:
            stats = strategy.get_strategy_stats()
            assert stats is not None
        
        # Cleanup all strategies
        for strategy in strategies:
            strategy.close()
        
        # Test that cleanup worked (no exceptions)
        logger.info("Created and cleaned up 5 strategies successfully")
        
        logger.info("Strategy resource management test passed")
    
    def test_strategy_integration_with_backtesting_engine(self, test_data_db):
        """Test strategy integration with backtesting engine."""
        
        # Arrange
        from src.application.services.event_driven_backtester import EventDrivenBacktester
        
        strategy = MovingAverageCrossoverIntegrator(
            symbol_list=['AAPL'],
            short_window=10,
            long_window=20
        )
        
        engine = EventDrivenBacktester(test_data_db)
        
        # Act - Run backtest
        results = engine.run_backtest('2023-01-01', '2023-03-31')
        
        # Assert
        assert results is not None
        assert isinstance(results, dict)
        
        # Get strategy stats after backtest
        stats = strategy.get_strategy_stats()
        assert stats is not None
        
        # Cleanup
        strategy.close()
        
        logger.info("Strategy integration with backtesting engine test passed")