#!/usr/bin/env python3
"""
Performance Tests
Tests system performance under load
"""

import pytest
import time
from decimal import Decimal
from src.domain.entities.portfolio.portfolio import Portfolio
from src.domain.value_objects.portfolio.money import Money
from src.domain.value_objects.market_data.symbol import Symbol


@pytest.mark.performance
class TestPortfolioPerformance:
    """Test portfolio performance under load."""
    
    def test_portfolio_creation_performance(self):
        """Test portfolio creation performance."""
        # Arrange
        start_time = time.time()
        
        # Act - Create many portfolios
        portfolios = []
        for i in range(1000):
            portfolio = Portfolio(
                name=f"Performance Test Portfolio {i}",
                cash_balance=Money(value=Decimal('100000'))
            )
            portfolios.append(portfolio)
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Assert
        assert len(portfolios) == 1000
        assert execution_time < 1.0, f"Portfolio creation too slow: {execution_time:.3f}s"
    
    def test_position_management_performance(self):
        """Test position management performance."""
        # Arrange
        portfolio = Portfolio(
            name="Performance Test Portfolio",
            cash_balance=Money(value=Decimal('1000000'))
        )
        
        start_time = time.time()
        
        # Act - Add many positions
        for i in range(1000):
            symbol = Symbol(value=f"SYMBOL{i}")
            portfolio.add_position({
                'symbol': symbol,
                'quantity': 100,
                'average_price': Decimal('100.00')
            })
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Assert
        assert len(portfolio.positions) == 1000
        assert execution_time < 2.0, f"Position management too slow: {execution_time:.3f}s"
    
    def test_portfolio_validation_performance(self):
        """Test portfolio validation performance."""
        # Arrange
        portfolio = Portfolio(
            name="Validation Performance Test",
            cash_balance=Money(value=Decimal('100000'))
        )
        
        # Add many positions
        for i in range(500):
            symbol = Symbol(value=f"SYMBOL{i}")
            portfolio.add_position({
                'symbol': symbol,
                'quantity': 100,
                'average_price': Decimal('100.00')
            })
        
        start_time = time.time()
        
        # Act - Validate portfolio
        validation_errors = portfolio.validate()
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Assert
        assert len(validation_errors) == 0
        assert execution_time < 0.5, f"Portfolio validation too slow: {execution_time:.3f}s"


@pytest.mark.performance
class TestValueObjectPerformance:
    """Test value object performance."""
    
    def test_money_creation_performance(self):
        """Test money creation performance."""
        start_time = time.time()
        
        # Act - Create many money objects
        money_objects = []
        for i in range(10000):
            money = Money(value=Decimal(f'{i}.50'))
            money_objects.append(money)
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Assert
        assert len(money_objects) == 10000
        assert execution_time < 1.0, f"Money creation too slow: {execution_time:.3f}s"
    
    def test_symbol_creation_performance(self):
        """Test symbol creation performance."""
        start_time = time.time()
        
        # Act - Create many symbols
        symbols = []
        for i in range(10000):
            symbol = Symbol(value=f"SYMBOL{i}")
            symbols.append(symbol)
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Assert
        assert len(symbols) == 10000
        assert execution_time < 1.0, f"Symbol creation too slow: {execution_time:.3f}s"
