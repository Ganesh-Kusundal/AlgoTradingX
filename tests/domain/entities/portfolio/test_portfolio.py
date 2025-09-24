#!/usr/bin/env python3
"""
Portfolio Entity Tests - Accurate Tests for Current Implementation
"""

import pytest
from decimal import Decimal
from datetime import datetime

from src.domain.entities.portfolio.portfolio import Portfolio
from src.domain.entities.portfolio.position import Position
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.money import Money
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.portfolio.quantity import Quantity


class TestPortfolio:
    """Test Portfolio entity with current implementation."""
    
    def test_portfolio_creation(self):
        """Test portfolio creation with required parameters."""
        # Arrange
        name = "Test Portfolio"
        cash_balance = Money(value=Decimal('100000'))
        
        # Act
        portfolio = Portfolio(name=name, cash_balance=cash_balance)
        
        # Assert
        assert portfolio.name == name
        assert portfolio.cash_balance.value == Decimal('100000')
        assert len(portfolio.positions) == 0
        assert portfolio.id is not None
        assert portfolio.created_at is not None
        assert portfolio.last_updated is None
    
    def test_add_position(self):
        """Test adding a position to portfolio."""
        # Arrange
        portfolio = Portfolio(name="Test", cash_balance=Money(value=Decimal('100000')))
        symbol = Symbol(value="AAPL")
        position = Position(
            symbol=symbol,
            quantity=Quantity(value=100),
            average_price=Price(value=Decimal('150'))
        )
        
        # Act
        portfolio.add_position(position)
        
        # Assert
        assert len(portfolio.positions) == 1
        assert "AAPL" in portfolio.positions
        assert portfolio.positions["AAPL"].symbol.value == "AAPL"
        assert portfolio.positions["AAPL"].quantity.value == 100
        assert portfolio.last_updated is not None
    
    def test_update_existing_position(self):
        """Test updating an existing position."""
        # Arrange
        portfolio = Portfolio(name="Test", cash_balance=Money(value=Decimal('100000')))
        symbol = Symbol(value="AAPL")
        
        # Add initial position
        initial_position = Position(
            symbol=symbol,
            quantity=Quantity(value=100),
            average_price=Price(value=Decimal('150'))
        )
        portfolio.add_position(initial_position)
        
        # Add more to the same position
        additional_position = Position(
            symbol=symbol,
            quantity=Quantity(value=50),
            average_price=Price(value=Decimal('160'))
        )
        
        # Act
        portfolio.add_position(additional_position)
        
        # Assert
        assert len(portfolio.positions) == 1
        updated_position = portfolio.positions["AAPL"]
        assert updated_position.quantity.value == 150  # 100 + 50
        
        # Check weighted average price calculation
        expected_avg_price = Decimal(((100 * 150) + (50 * 160)) / 150)
        assert abs(updated_position.average_price.value - expected_avg_price) < Decimal('0.01')
    
    def test_remove_position(self):
        """Test removing a position from portfolio."""
        # Arrange
        portfolio = Portfolio(name="Test", cash_balance=Money(value=Decimal('100000')))
        symbol = Symbol(value="AAPL")
        position = Position(
            symbol=symbol,
            quantity=Quantity(value=100),
            average_price=Price(value=Decimal('150'))
        )
        portfolio.add_position(position)
        
        # Act
        portfolio.remove_position(symbol)
        
        # Assert
        assert len(portfolio.positions) == 0
        assert "AAPL" not in portfolio.positions
    
    def test_get_position(self):
        """Test getting a position from portfolio."""
        # Arrange
        portfolio = Portfolio(name="Test", cash_balance=Money(value=Decimal('100000')))
        symbol = Symbol(value="AAPL")
        position = Position(
            symbol=symbol,
            quantity=Quantity(value=100),
            average_price=Price(value=Decimal('150'))
        )
        portfolio.add_position(position)
        
        # Act
        retrieved_position = portfolio.get_position(symbol)
        
        # Assert
        assert retrieved_position is not None
        assert retrieved_position.symbol.value == "AAPL"
        assert retrieved_position.quantity.value == 100
    
    def test_get_nonexistent_position(self):
        """Test getting a position that doesn't exist."""
        # Arrange
        portfolio = Portfolio(name="Test", cash_balance=Money(value=Decimal('100000')))
        symbol = Symbol(value="AAPL")
        
        # Act
        retrieved_position = portfolio.get_position(symbol)
        
        # Assert
        assert retrieved_position is None
    
    def test_portfolio_summary(self):
        """Test getting portfolio summary."""
        # Arrange
        portfolio = Portfolio(name="Test", cash_balance=Money(value=Decimal('50000')))
        
        # Add positions
        aapl_position = Position(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=100),
            average_price=Price(value=Decimal('150'))
        )
        portfolio.add_position(aapl_position)
        
        # Act
        summary = portfolio.get_summary()
        
        # Assert
        assert summary['name'] == "Test"
        assert summary['cash_balance'] == 50000.0
        assert summary['positions_count'] == 1
        assert "AAPL" in summary['symbols']
        assert summary['created_at'] is not None
    
    def test_portfolio_with_multiple_positions(self):
        """Test portfolio with multiple positions."""
        # Arrange
        portfolio = Portfolio(name="Test", cash_balance=Money(value=Decimal('100000')))
        
        # Add multiple positions
        aapl_position = Position(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=100),
            average_price=Price(value=Decimal('150'))
        )
        portfolio.add_position(aapl_position)
        
        msft_position = Position(
            symbol=Symbol(value="MSFT"),
            quantity=Quantity(value=50),
            average_price=Price(value=Decimal('200'))
        )
        portfolio.add_position(msft_position)
        
        # Act
        summary = portfolio.get_summary()
        
        # Assert
        assert len(portfolio.positions) == 2
        assert "AAPL" in portfolio.positions
        assert "MSFT" in portfolio.positions
        assert summary['positions_count'] == 2
        assert "AAPL" in summary['symbols']
        assert "MSFT" in summary['symbols']