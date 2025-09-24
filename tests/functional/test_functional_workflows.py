#!/usr/bin/env python3
"""
Functional Tests
Tests complete functional workflows
"""

import pytest
import tempfile
import os
from pathlib import Path
from decimal import Decimal
from src.domain.entities.portfolio.portfolio import Portfolio
from src.domain.value_objects.portfolio.money import Money
from src.domain.value_objects.market_data.symbol import Symbol


@pytest.mark.functional
class TestPortfolioFunctionalWorkflows:
    """Test complete portfolio functional workflows."""
    
    def test_complete_portfolio_workflow(self):
        """Test complete portfolio management workflow."""
        # Arrange
        portfolio = Portfolio(
            name="Functional Test Portfolio",
            cash_balance=Money(value=Decimal('1000000'))
        )
        
        # Act - Add multiple positions
        symbols = [Symbol(value=s) for s in ["AAPL", "MSFT", "GOOGL"]]
        for symbol in symbols:
            portfolio.add_position({
                'symbol': symbol,
                'quantity': 100,
                'average_price': Decimal('150.00')
            })
        
        # Assert - Verify portfolio state
        assert len(portfolio.positions) == 3
        assert portfolio.cash_balance.value == Decimal('1000000')
        
        for symbol in symbols:
            position = portfolio.get_position(symbol)
            assert position is not None
            assert position.quantity.value == 100
            assert position.average_price.value == Decimal('150.00')
    
    def test_portfolio_validation_workflow(self):
        """Test portfolio validation workflow."""
        # Arrange
        portfolio = Portfolio(
            name="Validation Test Portfolio",
            cash_balance=Money(value=Decimal('100000'))
        )
        
        # Act
        validation_errors = portfolio.validate()
        
        # Assert
        assert len(validation_errors) == 0, f"Portfolio validation failed: {validation_errors}"
        assert portfolio.name == "Validation Test Portfolio"
        assert portfolio.cash_balance.value == Decimal('100000')


@pytest.mark.functional
class TestValueObjectFunctionalWorkflows:
    """Test value object functional workflows."""
    
    def test_money_operations_workflow(self):
        """Test complete money operations workflow."""
        # Arrange
        initial_money = Money(value=Decimal('1000.00'))
        
        # Act - Simulate trading operations
        trade_amount = Decimal('150.50')
        remaining_money = initial_money.value - trade_amount
        
        # Assert
        assert remaining_money == Decimal('849.50')
        assert initial_money.value == Decimal('1000.00')  # Original unchanged
    
    def test_symbol_validation_workflow(self):
        """Test symbol validation workflow."""
        # Arrange & Act
        valid_symbols = ["AAPL", "MSFT", "GOOGL", "TSLA"]
        
        for symbol_str in valid_symbols:
            symbol = Symbol(value=symbol_str)
            assert symbol.value == symbol_str
        
        # Test invalid symbol
        with pytest.raises(ValueError):
            Symbol(value="")  # Empty symbol should fail
