#!/usr/bin/env python3
"""
Comprehensive unit tests for domain components to improve coverage.
"""

import pytest
from decimal import Decimal
from datetime import datetime
from uuid import uuid4

from src.domain.entities.portfolio.portfolio import Portfolio
from src.domain.entities.portfolio.position import Position
from src.domain.entities.trading.order import Order, OrderType, OrderSide, OrderStatus
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.money import Money
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.portfolio.quantity import Quantity
from src.domain.value_objects.market_data.timestamp import Timestamp
from src.domain.exceptions import (
    TradingSystemError,
    ValidationError,
    OrderExecutionError,
    PositionError,
    OrderError
)


class TestSymbolComprehensive:
    """Comprehensive tests for Symbol value object."""
    
    def test_symbol_creation_valid(self):
        """Test symbol creation with valid values."""
        symbol = Symbol(value="AAPL")
        assert symbol.value == "AAPL"
    
    def test_symbol_creation_case_sensitive(self):
        """Test symbol case sensitivity."""
        symbol1 = Symbol(value="AAPL")
        symbol2 = Symbol(value="GOOGL")
        assert symbol1 != symbol2
    
    def test_symbol_invalid_values(self):
        """Test symbol validation with invalid values."""
        with pytest.raises(Exception):
            Symbol(value="")
        
        with pytest.raises(Exception):
            Symbol(value=None)
    
    def test_symbol_string_representation(self):
        """Test symbol string representation."""
        symbol = Symbol(value="AAPL")
        assert str(symbol) == "AAPL"
    
    def test_symbol_equality(self):
        """Test symbol equality."""
        symbol1 = Symbol(value="AAPL")
        symbol2 = Symbol(value="AAPL")
        symbol3 = Symbol(value="MSFT")
        
        assert symbol1 == symbol2
        assert symbol1 != symbol3
    
    def test_symbol_hash(self):
        """Test symbol hashing."""
        symbol1 = Symbol(value="AAPL")
        symbol2 = Symbol(value="AAPL")
        
        assert hash(symbol1) == hash(symbol2)
        
        # Test in set
        symbols = {symbol1, symbol2}
        assert len(symbols) == 1


class TestMoneyComprehensive:
    """Comprehensive tests for Money value object."""
    
    def test_money_creation(self):
        """Test money creation with valid values."""
        money = Money(value=Decimal('1000.50'))
        assert money.value == Decimal('1000.50')
    
    def test_money_creation_with_int(self):
        """Test money creation with integer."""
        money = Money(value=1000)
        assert money.value == Decimal('1000')
    
    def test_money_creation_with_string(self):
        """Test money creation with string."""
        money = Money(value="1000.50")
        assert money.value == Decimal('1000.50')
    
    def test_money_negative_value_validation(self):
        """Test money validation with negative values."""
        with pytest.raises(Exception):
            Money(value=Decimal('-100'))
    
    def test_money_zero_value(self):
        """Test money with zero value."""
        money = Money(value=Decimal('0'))
        assert money.value == Decimal('0')
    
    def test_money_string_representation(self):
        """Test money string representation."""
        money = Money(value=Decimal('1000.50'))
        assert str(money) == "$1000.50"
    
    def test_money_addition(self):
        """Test money addition."""
        money1 = Money(value=Decimal('1000'))
        money2 = Money(value=Decimal('500'))
        result = money1 + money2
        assert result.value == Decimal('1500')
    
    def test_money_subtraction(self):
        """Test money subtraction."""
        money1 = Money(value=Decimal('1000'))
        money2 = Money(value=Decimal('300'))
        result = money1 - money2
        assert result.value == Decimal('700')
    
    def test_money_multiplication(self):
        """Test money multiplication."""
        money = Money(value=Decimal('1000'))
        result = money * Decimal('1.5')
        assert result.value == Decimal('1500')
    
    def test_money_division(self):
        """Test money division."""
        money = Money(value=Decimal('1000'))
        result = money / Decimal('2')
        assert result.value == Decimal('500')
    
    def test_money_comparison(self):
        """Test money comparison."""
        money1 = Money(value=Decimal('1000'))
        money2 = Money(value=Decimal('1000'))
        money3 = Money(value=Decimal('1500'))
        
        assert money1 == money2
        assert money1 != money3
        assert money1 < money3
        assert money3 > money1


class TestPriceComprehensive:
    """Comprehensive tests for Price value object."""
    
    def test_price_creation(self):
        """Test price creation with valid values."""
        price = Price(value=Decimal('150.75'))
        assert price.value == Decimal('150.75')
    
    def test_price_creation_with_int(self):
        """Test price creation with integer."""
        price = Price(value=150)
        assert price.value == Decimal('150')
    
    def test_price_creation_with_string(self):
        """Test price creation with string."""
        price = Price(value="150.75")
        assert price.value == Decimal('150.75')
    
    def test_price_negative_value_validation(self):
        """Test price validation with negative values."""
        with pytest.raises(Exception):
            Price(value=Decimal('-100'))
    
    def test_price_zero_value(self):
        """Test price with zero value."""
        price = Price(value=Decimal('0'))
        assert price.value == Decimal('0')
    
    def test_price_string_representation(self):
        """Test price string representation."""
        price = Price(value=Decimal('150.75'))
        assert str(price) == "$150.75"
    
    def test_price_addition(self):
        """Test price addition."""
        price1 = Price(value=Decimal('100'))
        price2 = Price(value=Decimal('50'))
        result = price1 + price2
        assert result.value == Decimal('150')
    
    def test_price_subtraction(self):
        """Test price subtraction."""
        price1 = Price(value=Decimal('100'))
        price2 = Price(value=Decimal('30'))
        result = price1 - price2
        assert result.value == Decimal('70')
    
    def test_price_multiplication(self):
        """Test price multiplication."""
        price = Price(value=Decimal('100'))
        result = price * Decimal('1.5')
        assert result.value == Decimal('150')
    
    def test_price_division(self):
        """Test price division."""
        price = Price(value=Decimal('100'))
        result = price / Decimal('2')
        assert result.value == Decimal('50')
    
    def test_price_comparison(self):
        """Test price comparison."""
        price1 = Price(value=Decimal('100'))
        price2 = Price(value=Decimal('100'))
        price3 = Price(value=Decimal('150'))
        
        assert price1 == price2
        assert price1 != price3
        assert price1 < price3
        assert price3 > price1


class TestQuantityComprehensive:
    """Comprehensive tests for Quantity value object."""
    
    def test_quantity_creation(self):
        """Test quantity creation with valid values."""
        quantity = Quantity(value=Decimal('100'))
        assert quantity.value == Decimal('100')
    
    def test_quantity_creation_with_int(self):
        """Test quantity creation with integer."""
        quantity = Quantity(value=100)
        assert quantity.value == Decimal('100')
    
    def test_quantity_creation_with_string(self):
        """Test quantity creation with string."""
        quantity = Quantity(value="100")
        assert quantity.value == Decimal('100')
    
    def test_quantity_negative_value_validation(self):
        """Test quantity validation with negative values."""
        with pytest.raises(Exception):
            Quantity(value=Decimal('-100'))
    
    def test_quantity_zero_value(self):
        """Test quantity with zero value."""
        quantity = Quantity(value=Decimal('0'))
        assert quantity.value == Decimal('0')
    
    def test_quantity_string_representation(self):
        """Test quantity string representation."""
        quantity = Quantity(value=Decimal('100'))
        assert str(quantity) == "100"
    
    def test_quantity_addition(self):
        """Test quantity addition."""
        quantity1 = Quantity(value=Decimal('100'))
        quantity2 = Quantity(value=Decimal('50'))
        result = quantity1 + quantity2
        assert result.value == Decimal('150')
    
    def test_quantity_subtraction(self):
        """Test quantity subtraction."""
        quantity1 = Quantity(value=Decimal('100'))
        quantity2 = Quantity(value=Decimal('30'))
        result = quantity1 - quantity2
        assert result.value == Decimal('70')
    
    def test_quantity_multiplication(self):
        """Test quantity multiplication."""
        quantity = Quantity(value=Decimal('100'))
        result = quantity * Decimal('1.5')
        assert result.value == Decimal('150')
    
    def test_quantity_division(self):
        """Test quantity division."""
        quantity = Quantity(value=Decimal('100'))
        result = quantity / Decimal('2')
        assert result.value == Decimal('50')
    
    def test_quantity_comparison(self):
        """Test quantity comparison."""
        quantity1 = Quantity(value=Decimal('100'))
        quantity2 = Quantity(value=Decimal('100'))
        quantity3 = Quantity(value=Decimal('150'))
        
        assert quantity1 == quantity2
        assert quantity1 != quantity3
        assert quantity1 < quantity3
        assert quantity3 > quantity1
    
    def test_quantity_is_zero(self):
        """Test quantity zero check."""
        zero_quantity = Quantity(value=Decimal('0'))
        non_zero_quantity = Quantity(value=Decimal('100'))
        
        assert zero_quantity.is_zero() is True
        assert non_zero_quantity.is_zero() is False
    
    def test_quantity_is_positive(self):
        """Test quantity positive check."""
        positive_quantity = Quantity(value=Decimal('100'))
        zero_quantity = Quantity(value=Decimal('0'))
        
        assert positive_quantity.is_positive() is True
        assert zero_quantity.is_positive() is False


class TestPositionComprehensive:
    """Comprehensive tests for Position entity."""
    
    def test_position_creation(self):
        """Test position creation."""
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=Decimal('100'))
        price = Price(value=Decimal('150.00'))
        
        position = Position(symbol=symbol, quantity=quantity, average_price=price)
        
        assert position.symbol == symbol
        assert position.quantity == quantity
        assert position.average_price == price
    
    def test_position_add_to_position(self):
        """Test adding to existing position."""
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=Decimal('100'))
        price = Price(value=Decimal('150.00'))
        
        position = Position(symbol=symbol, quantity=quantity, average_price=price)
        
        additional_quantity = Quantity(value=Decimal('50'))
        additional_price = Price(value=Decimal('160.00'))
        
        position.add_to_position(additional_quantity, additional_price)
        
        # Should have 150 shares at average price of ~153.33
        assert position.quantity.value == Decimal('150')
        assert position.average_price.value > Decimal('150')
        assert position.average_price.value < Decimal('160')


class TestPortfolioComprehensive:
    """Comprehensive tests for Portfolio entity."""
    
    def test_portfolio_creation(self):
        """Test portfolio creation."""
        name = "Test Portfolio"
        cash_balance = Money(value=Decimal('10000'))
        
        portfolio = Portfolio(name=name, cash_balance=cash_balance)
        
        assert portfolio.name == name
        assert portfolio.cash_balance == cash_balance
        assert len(portfolio.positions) == 0
        assert portfolio.id is not None
        assert portfolio.created_at is not None
    
    def test_portfolio_add_position(self):
        """Test adding position to portfolio."""
        portfolio = Portfolio(
            name="Test Portfolio",
            cash_balance=Money(value=Decimal('10000'))
        )
        
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=Decimal('100'))
        price = Price(value=Decimal('150.00'))
        
        position_data = {
            'symbol': symbol,
            'quantity': quantity,
            'average_price': price
        }
        
        portfolio.add_position(position_data)
        
        assert len(portfolio.positions) == 1
        assert "AAPL" in portfolio.positions
        assert portfolio.positions["AAPL"].quantity == quantity
        assert portfolio.positions["AAPL"].average_price == price
    
    def test_portfolio_get_position(self):
        """Test getting position from portfolio."""
        portfolio = Portfolio(
            name="Test Portfolio",
            cash_balance=Money(value=Decimal('10000'))
        )
        
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=Decimal('100'))
        price = Price(value=Decimal('150.00'))
        
        position_data = {
            'symbol': symbol,
            'quantity': quantity,
            'average_price': price
        }
        
        portfolio.add_position(position_data)
        
        retrieved_position = portfolio.get_position(symbol)
        assert retrieved_position is not None
        assert retrieved_position.quantity == quantity
        assert retrieved_position.average_price == price
    
    def test_portfolio_has_position(self):
        """Test checking if portfolio has position."""
        portfolio = Portfolio(
            name="Test Portfolio",
            cash_balance=Money(value=Decimal('10000'))
        )
        
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=Decimal('100'))
        price = Price(value=Decimal('150.00'))
        
        position_data = {
            'symbol': symbol,
            'quantity': quantity,
            'average_price': price
        }
        
        assert portfolio.has_position(symbol) is False
        
        portfolio.add_position(position_data)
        
        assert portfolio.has_position(symbol) is True
    
    def test_portfolio_remove_position(self):
        """Test removing position from portfolio."""
        portfolio = Portfolio(
            name="Test Portfolio",
            cash_balance=Money(value=Decimal('10000'))
        )
        
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=Decimal('100'))
        price = Price(value=Decimal('150.00'))
        
        position_data = {
            'symbol': symbol,
            'quantity': quantity,
            'average_price': price
        }
        
        portfolio.add_position(position_data)
        assert len(portfolio.positions) == 1
        
        removed_position = portfolio.remove_position(symbol)
        assert len(portfolio.positions) == 0
        assert removed_position is not None
        assert removed_position.quantity == quantity
    
    def test_portfolio_get_total_positions_count(self):
        """Test getting total positions count."""
        portfolio = Portfolio(
            name="Test Portfolio",
            cash_balance=Money(value=Decimal('10000'))
        )
        
        assert portfolio.get_total_positions_count() == 0
        
        # Add positions
        symbols = ["AAPL", "MSFT", "GOOGL"]
        for symbol_str in symbols:
            symbol = Symbol(value=symbol_str)
            quantity = Quantity(value=Decimal('100'))
            price = Price(value=Decimal('150.00'))
            
            position_data = {
                'symbol': symbol,
                'quantity': quantity,
                'average_price': price
            }
            
            portfolio.add_position(position_data)
        
        assert portfolio.get_total_positions_count() == 3
    
    def test_portfolio_get_symbols(self):
        """Test getting all symbols in portfolio."""
        portfolio = Portfolio(
            name="Test Portfolio",
            cash_balance=Money(value=Decimal('10000'))
        )
        
        assert len(portfolio.get_symbols()) == 0
        
        # Add positions
        symbols = ["AAPL", "MSFT", "GOOGL"]
        for symbol_str in symbols:
            symbol = Symbol(value=symbol_str)
            quantity = Quantity(value=Decimal('100'))
            price = Price(value=Decimal('150.00'))
            
            position_data = {
                'symbol': symbol,
                'quantity': quantity,
                'average_price': price
            }
            
            portfolio.add_position(position_data)
        
        portfolio_symbols = portfolio.get_symbols()
        assert len(portfolio_symbols) == 3
        assert all(isinstance(s, Symbol) for s in portfolio_symbols)
    
    def test_portfolio_update_cash_balance(self):
        """Test updating cash balance."""
        portfolio = Portfolio(
            name="Test Portfolio",
            cash_balance=Money(value=Decimal('10000'))
        )
        
        assert portfolio.cash_balance.value == Decimal('10000')
        
        new_amount = Money(value=Decimal('15000'))
        portfolio.update_cash_balance(new_amount)
        
        assert portfolio.cash_balance == new_amount
        assert portfolio.last_updated is not None


class TestOrderComprehensive:
    """Comprehensive tests for Order entity."""
    
    def test_order_creation(self):
        """Test order creation."""
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=Decimal('100'))
        price = Price(value=Decimal('150.00'))
        
        order = Order(
            symbol=symbol,
            quantity=quantity,
            price=price,
            side=OrderSide.BUY,
            order_type=OrderType.MARKET
        )
        
        assert order.symbol == symbol
        assert order.quantity == quantity
        assert order.price == price
        assert order.side == OrderSide.BUY
        assert order.order_type == OrderType.MARKET
        assert order.status == OrderStatus.PENDING
        assert order.id is not None
        assert order.created_at is not None
    
    def test_market_order_creation(self):
        """Test market order creation."""
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=Decimal('100'))
        
        order = Order.create_market_order(
            symbol=symbol,
            quantity=quantity,
            side=OrderSide.BUY
        )
        
        assert order.symbol == symbol
        assert order.quantity == quantity
        assert order.side == OrderSide.BUY
        assert order.order_type == OrderType.MARKET
        assert order.status == OrderStatus.PENDING
    
    def test_order_fill_partial(self):
        """Test partial order fill."""
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=Decimal('100'))
        price = Price(value=Decimal('150.00'))
        
        order = Order(
            symbol=symbol,
            quantity=quantity,
            price=price,
            side=OrderSide.BUY,
            order_type=OrderType.MARKET
        )
        
        fill_quantity = Quantity(value=Decimal('50'))
        fill_price = Price(value=Decimal('151.00'))
        
        order.fill(fill_quantity, fill_price)
        
        assert order.status == OrderStatus.PARTIALLY_FILLED
        assert order.filled_quantity == fill_quantity
        assert order.filled_price == fill_price
        assert order.remaining_quantity().value == Decimal('50')
    
    def test_order_fill_complete(self):
        """Test complete order fill."""
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=Decimal('100'))
        price = Price(value=Decimal('150.00'))
        
        order = Order(
            symbol=symbol,
            quantity=quantity,
            price=price,
            side=OrderSide.BUY,
            order_type=OrderType.MARKET
        )
        
        order.fill(quantity, price)
        
        assert order.status == OrderStatus.FILLED
        assert order.filled_quantity == quantity
        assert order.filled_price == price
        assert order.remaining_quantity().value == Decimal('0')
    
    def test_order_cancel(self):
        """Test order cancellation."""
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=Decimal('100'))
        price = Price(value=Decimal('150.00'))
        
        order = Order(
            symbol=symbol,
            quantity=quantity,
            price=price,
            side=OrderSide.BUY,
            order_type=OrderType.MARKET
        )
        
        order.cancel()
        
        assert order.status == OrderStatus.CANCELLED
    
    def test_order_cannot_fill_cancelled(self):
        """Test that cancelled orders cannot be filled."""
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=Decimal('100'))
        price = Price(value=Decimal('150.00'))
        
        order = Order(
            symbol=symbol,
            quantity=quantity,
            price=price,
            side=OrderSide.BUY,
            order_type=OrderType.MARKET
        )
        
        order.cancel()
        
        with pytest.raises(Exception):
            order.fill(quantity, price)
    
    def test_order_cannot_fill_filled(self):
        """Test that filled orders cannot be filled again."""
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=Decimal('100'))
        price = Price(value=Decimal('150.00'))
        
        order = Order(
            symbol=symbol,
            quantity=quantity,
            price=price,
            side=OrderSide.BUY,
            order_type=OrderType.MARKET
        )
        
        order.fill(quantity, price)
        
        with pytest.raises(Exception):
            order.fill(quantity, price)
    
    def test_order_cannot_cancel_filled(self):
        """Test that filled orders cannot be cancelled."""
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=Decimal('100'))
        price = Price(value=Decimal('150.00'))
        
        order = Order(
            symbol=symbol,
            quantity=quantity,
            price=price,
            side=OrderSide.BUY,
            order_type=OrderType.MARKET
        )
        
        order.fill(quantity, price)
        
        with pytest.raises(Exception):
            order.cancel()
    
    def test_order_remaining_quantity(self):
        """Test remaining quantity calculation."""
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=Decimal('100'))
        price = Price(value=Decimal('150.00'))
        
        order = Order(
            symbol=symbol,
            quantity=quantity,
            price=price,
            side=OrderSide.BUY,
            order_type=OrderType.MARKET
        )
        
        assert order.remaining_quantity() == quantity
        
        fill_quantity = Quantity(value=Decimal('30'))
        order.fill(fill_quantity, price)
        
        assert order.remaining_quantity().value == Decimal('70')
    
    def test_order_value(self):
        """Test order value calculation."""
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=Decimal('100'))
        price = Price(value=Decimal('150.00'))
        
        order = Order(
            symbol=symbol,
            quantity=quantity,
            price=price,
            side=OrderSide.BUY,
            order_type=OrderType.MARKET
        )
        
        assert order.order_value().value == Decimal('15000')
    
    def test_order_filled_value(self):
        """Test filled value calculation."""
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=Decimal('100'))
        price = Price(value=Decimal('150.00'))
        
        order = Order(
            symbol=symbol,
            quantity=quantity,
            price=price,
            side=OrderSide.BUY,
            order_type=OrderType.MARKET
        )
        
        fill_quantity = Quantity(value=Decimal('50'))
        fill_price = Price(value=Decimal('151.00'))
        order.fill(fill_quantity, fill_price)
        
        assert order.filled_value().value == Decimal('7550')
    
    def test_order_is_buy(self):
        """Test buy order identification."""
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=Decimal('100'))
        price = Price(value=Decimal('150.00'))
        
        buy_order = Order(
            symbol=symbol,
            quantity=quantity,
            price=price,
            side=OrderSide.BUY,
            order_type=OrderType.MARKET
        )
        
        sell_order = Order(
            symbol=symbol,
            quantity=quantity,
            price=price,
            side=OrderSide.SELL,
            order_type=OrderType.MARKET
        )
        
        assert buy_order.is_buy() is True
        assert sell_order.is_buy() is False
    
    def test_order_is_sell(self):
        """Test sell order identification."""
        symbol = Symbol(value="AAPL")
        quantity = Quantity(value=Decimal('100'))
        price = Price(value=Decimal('150.00'))
        
        buy_order = Order(
            symbol=symbol,
            quantity=quantity,
            price=price,
            side=OrderSide.BUY,
            order_type=OrderType.MARKET
        )
        
        sell_order = Order(
            symbol=symbol,
            quantity=quantity,
            price=price,
            side=OrderSide.SELL,
            order_type=OrderType.MARKET
        )
        
        assert buy_order.is_sell() is False
        assert sell_order.is_sell() is True


class TestTimestampComprehensive:
    """Comprehensive tests for Timestamp value object."""
    
    def test_timestamp_creation(self):
        """Test timestamp creation."""
        timestamp = Timestamp(value=datetime.now())
        assert timestamp.value is not None
        assert isinstance(timestamp.value, datetime)
    
    def test_timestamp_string_representation(self):
        """Test timestamp string representation."""
        dt = datetime(2024, 1, 15, 10, 30, 0)
        timestamp = Timestamp(value=dt)
        assert str(timestamp) == "2024-01-15 10:30:00"
    
    def test_timestamp_equality(self):
        """Test timestamp equality."""
        dt = datetime(2024, 1, 15, 10, 30, 0)
        timestamp1 = Timestamp(value=dt)
        timestamp2 = Timestamp(value=dt)
        
        assert timestamp1 == timestamp2
    
    def test_timestamp_hash(self):
        """Test timestamp hashing."""
        dt = datetime(2024, 1, 15, 10, 30, 0)
        timestamp1 = Timestamp(value=dt)
        timestamp2 = Timestamp(value=dt)
        
        assert hash(timestamp1) == hash(timestamp2)


class TestDomainExceptions:
    """Comprehensive tests for domain exceptions."""
    
    def test_trading_system_error(self):
        """Test TradingSystemError."""
        with pytest.raises(TradingSystemError):
            raise TradingSystemError("Test error", "TEST_ERROR")
    
    def test_validation_error(self):
        """Test ValidationError."""
        with pytest.raises(ValidationError):
            raise ValidationError("Validation failed", "field_name", "invalid_value")
    
    def test_order_execution_error(self):
        """Test OrderExecutionError."""
        with pytest.raises(OrderExecutionError):
            raise OrderExecutionError("Order execution failed", "order_123", "insufficient_funds")
    
    def test_position_error(self):
        """Test PositionError."""
        with pytest.raises(PositionError):
            raise PositionError("Position error", "AAPL", "add_position")
    
    def test_order_error(self):
        """Test OrderError."""
        with pytest.raises(OrderError):
            raise OrderError("Order error", "ORDER_ERROR")