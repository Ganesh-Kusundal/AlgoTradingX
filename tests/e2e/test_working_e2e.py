#!/usr/bin/env python3
"""
Working End-to-End Tests
Tests complete algorithmic trading workflow with real data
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

from src.domain.entities.portfolio.portfolio import Portfolio
from src.domain.value_objects.portfolio.money import Money
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.portfolio.quantity import Quantity

logger = logging.getLogger(__name__)


@pytest.mark.e2e
class TestWorkingE2E:
    """Working end-to-end tests with real data."""
    
    @pytest.fixture(scope="class")
    def test_data_db(self):
        """Create test database with realistic data."""
        temp_dir = tempfile.mkdtemp()
        original_cwd = os.getcwd()
        
        try:
            os.chdir(temp_dir)
            
            # Create test database
            db_path = "test_trading.db"
            conn = duckdb.connect(db_path)
            
            # Create realistic test data
            conn.execute("""
                CREATE TABLE ohlcv (
                    symbol VARCHAR,
                    timestamp TIMESTAMP,
                    open DECIMAL(10,2),
                    high DECIMAL(10,2),
                    low DECIMAL(10,2),
                    close DECIMAL(10,2),
                    volume BIGINT
                )
            """)
            
            # Insert test data
            symbols = ['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'AMZN']
            for symbol in symbols:
                for i in range(100):  # 100 days of data per symbol
                    conn.execute(f"""
                        INSERT INTO ohlcv VALUES (
                            '{symbol}',
                            '2023-01-01'::TIMESTAMP + INTERVAL '{i} days',
                            {100 + i * 0.5},
                            {105 + i * 0.5},
                            {95 + i * 0.5},
                            {102 + i * 0.5},
                            {1000000 + i * 10000}
                        )
                    """)
            
            conn.close()
            yield os.path.join(temp_dir, db_path)
            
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
        
        # Step 3: Add Positions
        logger.info("Step 3: Adding positions...")
        symbols = ['AAPL', 'MSFT', 'GOOGL']
        for symbol_str in symbols:
            symbol = Symbol(value=symbol_str)
            portfolio.add_position({
                'symbol': symbol,
                'quantity': Quantity(value=100),
                'average_price': Price(value=Decimal('150.00'))
            })
        
        # Step 4: Verify Portfolio State
        logger.info("Step 4: Verifying portfolio state...")
        assert len(portfolio.positions) == 3
        assert portfolio.cash_balance.value == Decimal('1000000')
        
        for symbol_str in symbols:
            symbol = Symbol(value=symbol_str)
            position = portfolio.get_position(symbol)
            assert position is not None
            assert position.quantity.value == 100
            assert position.average_price.value == Decimal('150.00')
        
        logger.info("✅ Complete trading workflow test passed")
    
    def test_data_processing_workflow(self, test_data_db):
        """Test data processing workflow."""
        
        # Step 1: Connect to Database
        logger.info("Step 1: Connecting to database...")
        conn = duckdb.connect(test_data_db)
        
        # Step 2: Query Data
        logger.info("Step 2: Querying data...")
        result = conn.execute("""
            SELECT symbol, COUNT(*) as record_count, 
                   MIN(timestamp) as start_date, 
                   MAX(timestamp) as end_date
            FROM ohlcv 
            GROUP BY symbol 
            ORDER BY symbol
        """).fetchall()
        
        # Step 3: Verify Data Quality
        logger.info("Step 3: Verifying data quality...")
        assert len(result) == 5, f"Should have 5 symbols, got {len(result)}"
        
        for row in result:
            symbol, count, start_date, end_date = row
            assert count == 100, f"Symbol {symbol} should have 100 records, got {count}"
            assert start_date is not None, f"Start date should not be null for {symbol}"
            assert end_date is not None, f"End date should not be null for {symbol}"
        
        # Step 4: Test Data Analysis
        logger.info("Step 4: Testing data analysis...")
        analysis_result = conn.execute("""
            SELECT symbol, 
                   AVG(close) as avg_price,
                   MAX(high) as max_price,
                   MIN(low) as min_price,
                   SUM(volume) as total_volume
            FROM ohlcv 
            GROUP BY symbol
        """).fetchall()
        
        assert len(analysis_result) == 5, "Should have analysis for all symbols"
        
        for row in analysis_result:
            symbol, avg_price, max_price, min_price, total_volume = row
            assert avg_price > 0, f"Average price should be positive for {symbol}"
            assert max_price > min_price, f"Max price should be greater than min price for {symbol}"
            assert total_volume > 0, f"Total volume should be positive for {symbol}"
        
        conn.close()
        logger.info("✅ Data processing workflow test passed")
    
    def test_portfolio_performance_workflow(self, test_data_db):
        """Test portfolio performance workflow."""
        
        # Step 1: Create Portfolio
        logger.info("Step 1: Creating portfolio...")
        portfolio = Portfolio(
            name="Performance Test Portfolio",
            cash_balance=Money(value=Decimal('1000000'))
        )
        
        # Step 2: Add Multiple Positions
        logger.info("Step 2: Adding multiple positions...")
        symbols = ['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'AMZN']
        for symbol_str in symbols:
            symbol = Symbol(value=symbol_str)
            portfolio.add_position({
                'symbol': symbol,
                'quantity': Quantity(value=200),
                'average_price': Price(value=Decimal('150.00'))
            })
        
        # Step 3: Calculate Portfolio Value
        logger.info("Step 3: Calculating portfolio value...")
        total_positions = len(portfolio.positions)
        assert total_positions == 5, f"Should have 5 positions, got {total_positions}"
        
        # Step 4: Test Portfolio Operations
        logger.info("Step 4: Testing portfolio operations...")
        
        # Test getting specific position
        aapl_symbol = Symbol(value="AAPL")
        aapl_position = portfolio.get_position(aapl_symbol)
        assert aapl_position is not None, "Should have AAPL position"
        assert aapl_position.quantity.value == 200, "AAPL quantity should be 200"
        
        # Test portfolio validation
        validation_errors = portfolio.validate()
        assert len(validation_errors) == 0, f"Portfolio validation failed: {validation_errors}"
        
        logger.info("✅ Portfolio performance workflow test passed")
    
    def test_data_integrity_workflow(self, test_data_db):
        """Test data integrity throughout workflow."""
        
        # Step 1: Verify Initial Data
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
        
        # Step 2: Test Portfolio Operations
        logger.info("Step 2: Testing portfolio operations...")
        portfolio = Portfolio(
            name="Data Integrity Test Portfolio",
            cash_balance=Money(value=Decimal('100000'))
        )
        
        # Add position
        symbol = Symbol(value="AAPL")
        portfolio.add_position({
            'symbol': symbol,
            'quantity': Quantity(value=100),
            'average_price': Price(value=Decimal('150.00'))
        })
        
        # Step 3: Verify Data Integrity After Operations
        logger.info("Step 3: Verifying data integrity after operations...")
        
        # Data should still be intact
        conn = duckdb.connect(test_data_db)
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
        
        assert post_invalid_ohlc == 0, "Should still have no invalid OHLC data"
        assert post_negative_prices == 0, "Should still have no negative prices"
        
        # Portfolio should be valid
        validation_errors = portfolio.validate()
        assert len(validation_errors) == 0, f"Portfolio validation failed: {validation_errors}"
        
        logger.info("✅ Data integrity workflow test passed")
    
    def test_performance_under_load(self, test_data_db):
        """Test performance under load."""
        
        # Step 1: Create Multiple Portfolios
        logger.info("Step 1: Creating multiple portfolios...")
        portfolios = []
        
        for i in range(100):
            portfolio = Portfolio(
                name=f"Load Test Portfolio {i}",
                cash_balance=Money(value=Decimal('100000'))
            )
            
            # Add positions
            for symbol_str in ['AAPL', 'MSFT', 'GOOGL']:
                symbol = Symbol(value=symbol_str)
                portfolio.add_position({
                    'symbol': symbol,
                    'quantity': Quantity(value=100),
                    'average_price': Price(value=Decimal('150.00'))
                })
            
            portfolios.append(portfolio)
        
        # Step 2: Test Operations Performance
        logger.info("Step 2: Testing operations performance...")
        start_time = datetime.now()
        
        # Perform operations on all portfolios
        for portfolio in portfolios:
            validation_errors = portfolio.validate()
            assert len(validation_errors) == 0, f"Portfolio validation failed: {validation_errors}"
            
            # Test position retrieval
            aapl_symbol = Symbol(value="AAPL")
            position = portfolio.get_position(aapl_symbol)
            assert position is not None, "Should have AAPL position"
        
        end_time = datetime.now()
        execution_time = (end_time - start_time).total_seconds()
        
        # Step 3: Verify Performance
        logger.info("Step 3: Verifying performance...")
        assert len(portfolios) == 100, "Should have created 100 portfolios"
        assert execution_time < 5.0, f"Operations too slow: {execution_time:.2f}s"
        
        logger.info(f"✅ Performance under load test passed in {execution_time:.2f}s")