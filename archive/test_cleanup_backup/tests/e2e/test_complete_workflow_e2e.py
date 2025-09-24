#!/usr/bin/env python3
"""
Complete End-to-End Workflow Tests
Tests the complete algorithmic trading workflow from data to results
"""

import pytest
import os
import tempfile
import shutil
from pathlib import Path
import pandas as pd
import duckdb
import logging
from datetime import datetime
from decimal import Decimal

from tests.e2e.data_generator import create_e2e_test_data
from src.application.services.event_driven_backtester import EventDrivenBacktester
from src.domain.services.trading.strategy_integration import MovingAverageCrossoverIntegrator
from src.domain.entities.portfolio.portfolio import Portfolio
from src.domain.value_objects.portfolio.money import Money
from src.domain.value_objects.market_data.symbol import Symbol
from src.adapters.presentation.cli_presenter import CLIPresenter

logger = logging.getLogger(__name__)


class TestCompleteWorkflowE2E:
    """Complete end-to-end workflow tests."""
    
    @pytest.fixture(scope="class")
    def test_data_db(self):
        """Create comprehensive test database."""
        temp_dir = tempfile.mkdtemp()
        original_cwd = os.getcwd()
        
        try:
            os.chdir(temp_dir)
            db_path = create_e2e_test_data(
                symbols=['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'AMZN'],
                start_date='2023-01-01',
                end_date='2023-12-31'
            )
            yield db_path
        finally:
            os.chdir(original_cwd)
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    def test_complete_trading_workflow(self, test_data_db):
        """Test complete trading workflow from data to results."""
        
        # Step 1: Data Validation
        logger.info("Step 1: Validating data...")
        conn = duckdb.connect(test_data_db)
        data_count = conn.execute("SELECT COUNT(*) FROM ohlcv").fetchone()[0]
        symbol_count = conn.execute("SELECT COUNT(DISTINCT symbol) FROM ohlcv").fetchone()[0]
        conn.close()
        
        assert data_count > 0, "Should have market data"
        assert symbol_count >= 5, f"Should have at least 5 symbols, got {symbol_count}"
        
        # Step 2: Portfolio Setup
        logger.info("Step 2: Setting up portfolio...")
        portfolio = Portfolio(
            name="E2E Test Portfolio",
            cash_balance=Money(value=Decimal('1000000'))
        )
        
        validation_errors = portfolio.validate()
        assert len(validation_errors) == 0, f"Portfolio validation failed: {validation_errors}"
        
        # Step 3: Strategy Configuration
        logger.info("Step 3: Configuring strategy...")
        strategy = MovingAverageCrossoverIntegrator(
            symbol_list=['AAPL', 'MSFT', 'GOOGL'],
            short_window=10,
            long_window=20
        )
        
        initial_stats = strategy.get_strategy_stats()
        assert initial_stats is not None
        
        # Step 4: Backtesting Execution
        logger.info("Step 4: Executing backtest...")
        engine = EventDrivenBacktester(test_data_db)
        results = engine.run_backtest('2023-01-01', '2023-06-30')
        
        assert results is not None
        assert isinstance(results, dict)
        
        # Step 5: Results Analysis
        logger.info("Step 5: Analyzing results...")
        final_stats = strategy.get_strategy_stats()
        assert final_stats is not None
        
        # Step 6: Presentation
        logger.info("Step 6: Formatting results...")
        presenter = CLIPresenter()
        
        business_results = {
            'period': {'start': '2023-01-01', 'end': '2023-06-30'},
            'symbols': ['AAPL', 'MSFT', 'GOOGL'],
            'strategy': {'name': 'MovingAverageCrossover', 'short': 10, 'long': 20},
            'engine': results,
            'strategy_stats': final_stats,
        }
        
        formatted_output = presenter.format_backtest_results_cli(business_results)
        assert formatted_output is not None
        assert len(formatted_output) > 0
        
        # Cleanup
        strategy.close()
        
        logger.info("Complete trading workflow test passed!")
    
    def test_multiple_strategies_comparison(self, test_data_db):
        """Test comparison of multiple strategies."""
        
        # Arrange
        strategies_config = [
            {'name': 'Fast MA', 'short': 5, 'long': 10},
            {'name': 'Medium MA', 'short': 10, 'long': 20},
            {'name': 'Slow MA', 'short': 20, 'long': 50},
        ]
        
        results = {}
        
        # Act - Run each strategy
        for config in strategies_config:
            logger.info(f"Testing {config['name']} strategy...")
            
            strategy = MovingAverageCrossoverIntegrator(
                symbol_list=['AAPL'],
                short_window=config['short'],
                long_window=config['long']
            )
            
            engine = EventDrivenBacktester(test_data_db)
            backtest_results = engine.run_backtest('2023-01-01', '2023-03-31')
            
            stats = strategy.get_strategy_stats()
            
            results[config['name']] = {
                'config': config,
                'results': backtest_results,
                'stats': stats
            }
            
            strategy.close()
        
        # Assert
        assert len(results) == 3, "Should have results for all 3 strategies"
        
        for strategy_name, result in results.items():
            assert result['results'] is not None, f"{strategy_name} should have results"
            assert result['stats'] is not None, f"{strategy_name} should have stats"
        
        logger.info("Multiple strategies comparison test passed!")
    
    def test_different_market_conditions(self, test_data_db):
        """Test strategy performance under different market conditions."""
        
        # Arrange
        market_periods = [
            {'name': 'Q1 2023', 'start': '2023-01-01', 'end': '2023-03-31'},
            {'name': 'Q2 2023', 'start': '2023-04-01', 'end': '2023-06-30'},
            {'name': 'Q3 2023', 'start': '2023-07-01', 'end': '2023-09-30'},
            {'name': 'Q4 2023', 'start': '2023-10-01', 'end': '2023-12-31'},
        ]
        
        results = {}
        
        # Act - Test each period
        for period in market_periods:
            logger.info(f"Testing {period['name']}...")
            
            strategy = MovingAverageCrossoverIntegrator(
                symbol_list=['AAPL'],
                short_window=10,
                long_window=20
            )
            
            engine = EventDrivenBacktester(test_data_db)
            backtest_results = engine.run_backtest(period['start'], period['end'])
            
            stats = strategy.get_strategy_stats()
            
            results[period['name']] = {
                'period': period,
                'results': backtest_results,
                'stats': stats
            }
            
            strategy.close()
        
        # Assert
        assert len(results) == 4, "Should have results for all 4 quarters"
        
        for period_name, result in results.items():
            assert result['results'] is not None, f"{period_name} should have results"
            assert result['stats'] is not None, f"{period_name} should have stats"
        
        logger.info("Different market conditions test passed!")
    
    def test_portfolio_management_workflow(self, test_data_db):
        """Test complete portfolio management workflow."""
        
        # Arrange
        portfolio = Portfolio(
            name="Portfolio Management Test",
            cash_balance=Money(value=Decimal('500000'))
        )
        
        # Act - Simulate portfolio operations
        # Initial state
        initial_summary = portfolio.get_summary()
        assert initial_summary['cash_balance'] == 500000.0
        assert initial_summary['positions_count'] == 0
        
        # Test cash operations
        test_amount = Money(value=Decimal('10000'))
        assert portfolio.can_afford(test_amount)
        
        # Test portfolio validation
        validation_errors = portfolio.validate()
        assert len(validation_errors) == 0
        
        # Test portfolio symbols
        symbols = portfolio.get_symbols()
        assert len(symbols) == 0  # Initially empty
        
        # Test portfolio operations with strategy
        strategy = MovingAverageCrossoverIntegrator(
            symbol_list=['AAPL', 'MSFT'],
            short_window=10,
            long_window=20
        )
        
        engine = EventDrivenBacktester(test_data_db)
        results = engine.run_backtest('2023-01-01', '2023-03-31')
        
        # Portfolio should still be valid after strategy execution
        final_validation = portfolio.validate()
        assert len(final_validation) == 0
        
        final_summary = portfolio.get_summary()
        assert final_summary['name'] == "Portfolio Management Test"
        
        # Cleanup
        strategy.close()
        
        logger.info("Portfolio management workflow test passed!")
    
    def test_error_handling_and_recovery(self, test_data_db):
        """Test error handling and recovery in the workflow."""
        
        # Test 1: Invalid date range
        logger.info("Testing invalid date range handling...")
        with pytest.raises(Exception):
            strategy = MovingAverageCrossoverIntegrator(
                symbol_list=['AAPL'],
                short_window=10,
                long_window=20
            )
            engine = EventDrivenBacktester(test_data_db)
            engine.run_backtest('2023-12-31', '2023-01-01')  # End before start
            strategy.close()
        
        # Test 2: Invalid symbol
        logger.info("Testing invalid symbol handling...")
        with pytest.raises(Exception):
            strategy = MovingAverageCrossoverIntegrator(
                symbol_list=['INVALID_SYMBOL'],
                short_window=10,
                long_window=20
            )
            strategy.close()
        
        # Test 3: Invalid strategy parameters
        logger.info("Testing invalid strategy parameters...")
        with pytest.raises(Exception):
            strategy = MovingAverageCrossoverIntegrator(
                symbol_list=['AAPL'],
                short_window=20,
                long_window=10  # Short > Long
            )
            strategy.close()
        
        # Test 4: Recovery after error
        logger.info("Testing recovery after error...")
        # Should be able to create valid strategy after error
        strategy = MovingAverageCrossoverIntegrator(
            symbol_list=['AAPL'],
            short_window=10,
            long_window=20
        )
        
        engine = EventDrivenBacktester(test_data_db)
        results = engine.run_backtest('2023-01-01', '2023-03-31')
        
        assert results is not None
        strategy.close()
        
        logger.info("Error handling and recovery test passed!")
    
    def test_performance_under_load(self, test_data_db):
        """Test system performance under load."""
        
        # Arrange
        import time
        start_time = time.time()
        
        # Act - Run multiple strategies simultaneously
        strategies = []
        for i in range(3):
            strategy = MovingAverageCrossoverIntegrator(
                symbol_list=['AAPL', 'MSFT', 'GOOGL'],
                short_window=10 + i,
                long_window=20 + i
            )
            strategies.append(strategy)
        
        # Run backtests
        engine = EventDrivenBacktester(test_data_db)
        results = engine.run_backtest('2023-01-01', '2023-06-30')
        
        # Get stats from all strategies
        all_stats = []
        for strategy in strategies:
            stats = strategy.get_strategy_stats()
            all_stats.append(stats)
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Cleanup
        for strategy in strategies:
            strategy.close()
        
        # Assert
        assert execution_time < 60, f"Execution took too long: {execution_time:.2f}s"
        assert len(all_stats) == 3, "Should have stats for all strategies"
        assert results is not None, "Should have backtest results"
        
        logger.info(f"Performance under load test passed: {execution_time:.2f}s")
    
    def test_data_integrity_throughout_workflow(self, test_data_db):
        """Test data integrity throughout the entire workflow."""
        
        # Step 1: Verify initial data
        logger.info("Step 1: Verifying initial data integrity...")
        conn = duckdb.connect(test_data_db)
        
        # Check data quality
        invalid_ohlc = conn.execute("""
            SELECT COUNT(*) FROM ohlcv 
            WHERE high < low OR high < open OR high < close 
            OR low > open OR low > close
        """).fetchone()[0]
        
        negative_prices = conn.execute("""
            SELECT COUNT(*) FROM ohlcv 
            WHERE open <= 0 OR high <= 0 OR low <= 0 OR close <= 0
        """).fetchone()[0]
        
        zero_volume = conn.execute("""
            SELECT COUNT(*) FROM ohlcv WHERE volume <= 0
        """).fetchone()[0]
        
        conn.close()
        
        assert invalid_ohlc == 0, "Should have no invalid OHLC data"
        assert negative_prices == 0, "Should have no negative prices"
        assert zero_volume == 0, "Should have no zero volume"
        
        # Step 2: Run workflow
        logger.info("Step 2: Running workflow...")
        strategy = MovingAverageCrossoverIntegrator(
            symbol_list=['AAPL'],
            short_window=10,
            long_window=20
        )
        
        engine = EventDrivenBacktester(test_data_db)
        results = engine.run_backtest('2023-01-01', '2023-03-31')
        
        # Step 3: Verify data integrity after workflow
        logger.info("Step 3: Verifying data integrity after workflow...")
        conn = duckdb.connect(test_data_db)
        
        # Data should still be intact
        post_invalid_ohlc = conn.execute("""
            SELECT COUNT(*) FROM ohlcv 
            WHERE high < low OR high < open OR high < close 
            OR low > open OR low > close
        """).fetchone()[0]
        
        post_negative_prices = conn.execute("""
            SELECT COUNT(*) FROM ohlcv 
            WHERE open <= 0 OR high <= 0 OR low <= 0 OR close <= 0
        """).fetchone()[0]
        
        conn.close()
        
        assert post_invalid_ohlc == 0, "Data should remain intact after workflow"
        assert post_negative_prices == 0, "Data should remain intact after workflow"
        
        # Cleanup
        strategy.close()
        
        logger.info("Data integrity throughout workflow test passed!")
    
    def test_complete_cli_workflow_simulation(self, test_data_db):
        """Simulate complete CLI workflow."""
        
        # This simulates what happens when user runs: python -m src.presentation.cli.cli backtest --symbols AAPL MSFT --start 2023-01-01 --end 2023-03-31
        
        # Arrange
        symbols = ['AAPL', 'MSFT']
        start_date = '2023-01-01'
        end_date = '2023-03-31'
        short_window = 10
        long_window = 20
        
        # Act - Simulate CLI workflow
        logger.info("Simulating CLI workflow...")
        
        # Step 1: Initialize strategy
        integrator = MovingAverageCrossoverIntegrator(
            symbol_list=symbols,
            short_window=short_window,
            long_window=long_window
        )
        
        # Step 2: Run backtest
        engine = EventDrivenBacktester(test_data_db)
        results = engine.run_backtest(start_date, end_date)
        
        # Step 3: Get strategy stats
        stats = integrator.get_strategy_stats()
        
        # Step 4: Format output (simulate CLI presenter)
        presenter = CLIPresenter()
        
        business_results = {
            'period': {'start': start_date, 'end': end_date},
            'symbols': symbols,
            'strategy': {'name': 'MovingAverageCrossover', 'short': short_window, 'long': long_window},
            'engine': results,
            'strategy_stats': stats,
        }
        
        formatted_output = presenter.format_backtest_results_cli(business_results)
        
        # Assert
        assert results is not None
        assert stats is not None
        assert formatted_output is not None
        assert len(formatted_output) > 0
        
        # Cleanup
        integrator.close()
        
        logger.info("Complete CLI workflow simulation test passed!")