
import pytest
from decimal import Decimal
from datetime import datetime

from src.domain.entities.portfolio.position import Position
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.portfolio.quantity import Quantity
from src.domain.value_objects.portfolio.money import Money
from src.domain.value_objects.trading.percentage import Percentage


class TestPosition:
    """Test Position entity with current implementation."""
    
    def test_position_creation(self):
        """Test position creation with required parameters."""
        # Arrange
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=Decimal('100'))
        average_price = Price(value=Decimal('150'))
        
        # Act
        position = Position(
            symbol=symbol,
            quantity=quantity,
            average_price=average_price
        )
        
        # Assert
        assert position.symbol.value == "AAPL"
        assert position.quantity.value == Decimal('100')
        assert position.average_price.value == Decimal('150')
        assert position.id is not None
        assert position.created_at is not None
        assert position.last_updated is not None
    
    def test_add_to_position(self):
        """Test adding to existing position."""
        # Arrange
        position = Position(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=Decimal('100')),
            average_price=Price(value=Decimal('150'))
        )
        
        additional_quantity = Quantity(value=Decimal('50'))
        additional_price = Price(value=Decimal('160'))
        
        # Act
        position.add_to_position(additional_quantity, additional_price)
        
        # Assert
        assert position.quantity.value == Decimal('150')  # 100 + 50
        
        # Check weighted average price calculation (with Decimal precision tolerance)
        expected_avg_price = Decimal(((Decimal('100') * Decimal('150')) + (Decimal('50') * Decimal('160'))) / Decimal('150'))
        assert abs(position.average_price.value - expected_avg_price) < Decimal('0.000000000001')
        assert position.last_updated is not None
    
    def test_remove_from_position(self):
        """Test removing from existing position."""
        # Arrange
        position = Position(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=Decimal('100')),
            average_price=Price(value=Decimal('150'))
        )
        
        remove_quantity = Quantity(value=Decimal('30'))
        
        # Act
        position.remove_from_position(remove_quantity)
        
        # Assert
        assert position.quantity.value == Decimal('70')  # 100 - 30
        assert position.average_price.value == Decimal('150')  # Price doesn't change
        assert position.last_updated is not None
    
    def test_remove_more_than_available(self):
        """Test removing more quantity than available."""
        # Arrange
        position = Position(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=Decimal('100')),
            average_price=Price(value=Decimal('150'))
        )
        
        remove_quantity = Quantity(value=Decimal('150'))  # More than available
        
        # Act & Assert
        with pytest.raises(ValueError, match="Cannot remove more quantity than available"):
            position.remove_from_position(remove_quantity)
    
    def test_position_value(self):
        """Test calculating position value."""
        # Arrange
        position = Position(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=Decimal('100')),
            average_price=Price(value=Decimal('150'))
        )
        
        # Act
        value = position.get_value()
        
        # Assert
        assert value.value == Decimal('15000')  # 100 * 150
    
    def test_position_unrealized_pnl(self):
        """Test calculating unrealized P&L."""
        # Arrange
        position = Position(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=Decimal('100')),
            average_price=Price(value=Decimal('150'))
        )
        
        current_price = Price(value=Decimal('160'))
        
        # Act
        pnl = position.get_unrealized_pnl(current_price)
        
        # Assert
        assert pnl.value == Decimal('1000')  # 100 * (160 - 150)
    
    def test_position_unrealized_pnl_loss(self):
        """Test calculating unrealized P&L with loss."""
        # Arrange
        position = Position(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=Decimal('100')),
            average_price=Price(value=Decimal('150'))
        )
        
        current_price = Price(value=Decimal('140'))
        
        # Act
        pnl = position.get_unrealized_pnl(current_price)
        
        # Assert
        assert pnl.value == Decimal('-1000')  # 100 * (140 - 150)
    
    def test_position_percentage_change(self):
        """Test calculating percentage change."""
        # Arrange
        position = Position(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=Decimal('100')),
            average_price=Price(value=Decimal('150'))
        )
        
        current_price = Price(value=Decimal('165'))
        
        # Act
        percentage_change = position.get_percentage_change(current_price)
        
        # Assert
        expected_change = Percentage(value=Decimal('0.1')) # (165-150)/150 = 0.1
        assert percentage_change == expected_change
    
    def test_position_is_empty(self):
        """Test checking if position is empty."""
        # Arrange
        position = Position(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=Decimal('0')),
            average_price=Price(value=Decimal('150'))
        )
        
        # Act
        is_empty = position.is_empty()
        
        # Assert
        assert is_empty is True
    
    def test_position_is_not_empty(self):
        """Test checking if position is not empty."""
        # Arrange
        position = Position(
            symbol=Symbol(value="AAPL"),
            quantity=Quantity(value=Decimal('100')),
            average_price=Price(value=Decimal('150'))
        )
        
        # Act
        is_empty = position.is_empty()
        
        # Assert
        assert is_empty is False
