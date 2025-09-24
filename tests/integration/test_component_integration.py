#!/usr/bin/env python3
"""
Integration Tests
Tests component integration without mocking
"""

import pytest
from decimal import Decimal
from src.domain.entities.portfolio.portfolio import Portfolio
from src.domain.value_objects.portfolio.money import Money
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.portfolio.quantity import Quantity


@pytest.mark.integration
class TestPortfolioIntegration:
    """Test portfolio integration with value objects."""
    
    def test_portfolio_with_real_value_objects(self):
        """Test portfolio integration with real value objects."""
        # Arrange
        portfolio = Portfolio(
            name="Integration Test Portfolio",
            cash_balance=Money(value=Decimal('100000'))
        )
        
        symbol = Symbol(value="AAPL")
        price = Price(value=Decimal('150.50'))
        quantity = Quantity(value=100)
        
        # Act
        portfolio.add_position({
            'symbol': symbol,
            'quantity': quantity,
            'average_price': price
        })
        
        # Assert
        assert portfolio.get_position(symbol) is not None
        assert portfolio.get_position(symbol).quantity.value == 100
        assert portfolio.get_position(symbol).average_price.value == Decimal('150.50')
    
    def test_portfolio_cash_balance_integration(self):
        """Test portfolio cash balance integration."""
        # Arrange
        initial_cash = Money(value=Decimal('100000'))
        portfolio = Portfolio(
            name="Cash Integration Test",
            cash_balance=initial_cash
        )
        
        # Act & Assert
        assert portfolio.cash_balance.value == Decimal('100000')
        assert portfolio.cash_balance == initial_cash


@pytest.mark.integration
class TestValueObjectIntegration:
    """Test value object integration."""
    
    def test_money_price_quantity_integration(self):
        """Test integration between money, price, and quantity."""
        # Arrange
        money = Money(value=Decimal('1100.50'))
        price = Price(value=Decimal('50.25'))
        quantity = Quantity(value=20)
        
        # Act
        total_value = price.value * quantity.value
        
        # Assert
        assert total_value == Decimal('1005.00')
        assert money.value > total_value  # Should have enough money
    
    def test_symbol_integration_with_other_objects(self):
        """Test symbol integration with other value objects."""
        # Arrange
        symbol = Symbol(value="AAPL")
        price = Price(value=Decimal('150.00'))
        quantity = Quantity(value=100)
        
        # Act & Assert
        assert symbol.value == "AAPL"
        assert price.value == Decimal('150.00')
        assert quantity.value == 100
