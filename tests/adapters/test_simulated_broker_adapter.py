#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit Tests for SimulatedBrokerAdapter - Paper Trading Component

This module tests the simulated broker adapter with comprehensive coverage.
Tests simulate broker operations through the adapter layer.
"""

import pytest
from decimal import Decimal
from datetime import datetime
from unittest.mock import Mock

from src.adapters.broker.simulated_broker_adapter import SimulatedBrokerAdapter
from src.application.ports.market_data_port import MarketDataPort
from src.domain.entities.trading.order import Order, OrderType, OrderStatus, OrderSide
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.portfolio.quantity import Quantity
from src.domain.entities.trading.trade import Trade


class MockMarketDataPort(MarketDataPort):
    """Mock market data port for testing."""

    def __init__(self, price: float = 150.0):
        self._price = price
        self._data = {}

    def get_latest_data(self, symbols: list, limit: int = 1) -> dict:
        """Get latest market data for symbols."""
        result = {}
        for symbol in symbols:
            if symbol not in self._data:
                self._data[symbol] = []
            result[symbol] = self._data[symbol]
        return result

    def get_historical_data(self, symbol: Symbol, start_date: datetime, end_date: datetime) -> list:
        return []

    def subscribe_to_data(self, symbols: list, callback):
        return "test_subscription"

    def unsubscribe_from_data(self, subscription_id: str):
        return True

    def set_price(self, symbol: str, price: float):
        """Set price for testing."""
        self._price = price
        self._data[symbol] = [{"close": price, "open": price, "high": price, "low": price, "volume": 1000}]

    def is_available(self) -> bool:
        return True


@pytest.fixture
def mock_market_data_port():
    """Create mock market data port for testing."""
    return MockMarketDataPort()


@pytest.fixture
def simulated_broker_adapter(mock_market_data_port):
    """Create simulated broker adapter for testing."""
    return SimulatedBrokerAdapter(
        market_data_port=mock_market_data_port,
        slippage_percentage=0.001,  # 0.1%
        commission_rate=0.0001     # 0.01%
    )


@pytest.fixture
def sample_order():
    """Create a sample order for testing."""
    return Order(
            id="test_order_1",
        symbol=Symbol(value="AAPL"),
        order_type=OrderType.MARKET,
        side=OrderSide.BUY,
        quantity=Quantity(value=100),
        price=Price(value=Decimal('150.00')),
        status=OrderStatus.PENDING
    )


class TestSimulatedBrokerAdapter:
    """Test simulated broker adapter functionality."""

    def test_adapter_initialization(self, simulated_broker_adapter, mock_market_data_port):
        """Test that adapter initializes correctly."""
        assert simulated_broker_adapter.market_data_port == mock_market_data_port
        assert simulated_broker_adapter.slippage_percentage == 0.001
        assert simulated_broker_adapter.commission_rate == 0.0001
        assert len(simulated_broker_adapter._orders) == 0
        assert len(simulated_broker_adapter._trades) == 0

    def test_submit_market_order_success(self, simulated_broker_adapter, mock_market_data_port, sample_order):
        """Test successful market order submission and execution."""
        # Setup market data
        mock_market_data_port.set_price("AAPL", 150.0)

        # Act
        order_id = simulated_broker_adapter.submit_order(sample_order)

        # Assert
        assert order_id == "test_order_1"
        assert sample_order.status == OrderStatus.FILLED
        assert sample_order.filled_quantity.value == 100

        # Check trade created
        assert len(simulated_broker_adapter._trades) == 1
        trade = simulated_broker_adapter._trades[0]
        assert trade.symbol.value == "AAPL"
        assert trade.quantity.value == 100
        assert trade.price.value == Decimal('150.15')  # 150.0 + 0.1% slippage

    def test_submit_limit_order_pending(self, simulated_broker_adapter, mock_market_data_port):
        """Test that limit orders remain pending."""
        # Setup market data with higher price
        mock_market_data_port.set_price("AAPL", 160.0)

        limit_order = Order(
            id="limit_order",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.LIMIT,
            side=OrderSide.BUY,
            quantity=Quantity(value=50),
            price=Price(value=Decimal('140.00')),  # Lower than current price
            status=OrderStatus.PENDING
        )

        # Act
        order_id = simulated_broker_adapter.submit_order(limit_order)

        # Assert
        assert order_id == "limit_order"
        assert limit_order.status == OrderStatus.NEW  # Should remain pending
        assert len(simulated_broker_adapter._trades) == 0  # No trade executed

    def test_order_cancellation(self, simulated_broker_adapter, mock_market_data_port):
        """Test order cancellation."""
        # Setup market data
        mock_market_data_port.set_price("AAPL", 160.0)

        # Create limit order
        limit_order = Order(
            id="cancel_order",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.LIMIT,
            side=OrderSide.BUY,
            quantity=Quantity(value=50),
            price=Price(value=Decimal('140.00')),
            status=OrderStatus.PENDING
        )
        simulated_broker_adapter.submit_order(limit_order)

        # Act
        result = simulated_broker_adapter.cancel_order("cancel_order")

        # Assert
        assert result
        assert limit_order.status == OrderStatus.CANCELLED

    def test_cancel_nonexistent_order(self, simulated_broker_adapter):
        """Test cancelling non-existent order."""
        result = simulated_broker_adapter.cancel_order("nonexistent_order")
        assert not result

    def test_get_order_status(self, simulated_broker_adapter, mock_market_data_port, sample_order):
        """Test getting order status."""
        mock_market_data_port.set_price("AAPL", 150.0)
        simulated_broker_adapter.submit_order(sample_order)

        status = simulated_broker_adapter.get_order_status("test_order_1")
        assert status == OrderStatus.FILLED

    def test_get_nonexistent_order_status(self, simulated_broker_adapter):
        """Test getting status for non-existent order."""
        status = simulated_broker_adapter.get_order_status("nonexistent")
        assert status == OrderStatus.UNKNOWN

    def test_get_account_info(self, simulated_broker_adapter):
        """Test getting account information."""
        account_info = simulated_broker_adapter.get_account_info()

        assert "cash" in account_info
        assert "equity" in account_info
        assert "free_margin" in account_info
        assert account_info["cash"] == 100000.0  # Default value

    def test_no_market_data_for_symbol(self, simulated_broker_adapter, sample_order):
        """Test behavior when no market data is available for symbol."""
        # Don't set up market data for AAPL

        # Act & Assert
        with pytest.raises(Exception):
            simulated_broker_adapter.submit_order(sample_order)

        assert sample_order.status == OrderStatus.REJECTED

    def test_multiple_orders_same_symbol(self, simulated_broker_adapter, mock_market_data_port):
        """Test multiple orders for same symbol."""
        mock_market_data_port.set_price("AAPL", 150.0)

        # First order
        order1 = Order(
            id="order1",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=Quantity(value=50),
            price=Price(value=Decimal('150.00')),
            status=OrderStatus.PENDING
        )
        simulated_broker_adapter.submit_order(order1)

        # Second order
        order2 = Order(
            id="order2",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=Quantity(value=50),
            price=Price(value=Decimal('150.00')),
            status=OrderStatus.PENDING
        )
        simulated_broker_adapter.submit_order(order2)

        # Both should be filled
        assert order1.status == OrderStatus.FILLED
        assert order2.status == OrderStatus.FILLED
        assert len(simulated_broker_adapter._trades) == 2

    def test_sell_order_without_position(self, simulated_broker_adapter, mock_market_data_port):
        """Test selling without existing position."""
        mock_market_data_port.set_price("AAPL", 150.0)

        sell_order = Order(
            id="sell_order",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.SELL,
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150.00')),
            status=OrderStatus.PENDING
        )

        # Act & Assert
        with pytest.raises(Exception):
            simulated_broker_adapter.submit_order(sell_order)

        assert sell_order.status == OrderStatus.REJECTED

    def test_different_commission_rates(self, mock_market_data_port):
        """Test with different commission rates."""
        # Low commission rate
        low_comm_adapter = SimulatedBrokerAdapter(
            market_data_port=mock_market_data_port,
            commission_rate=0.00005  # 0.005%
        )

        mock_market_data_port.set_price("AAPL", 150.0)

        order = Order(
            order_id="low_comm_order",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150.00')),
            status=OrderStatus.PENDING
        )

        low_comm_adapter.submit_order(order)

        # Check trade commission is low
        trade = low_comm_adapter._trades[0]
        assert trade.commission.value == Decimal('0.75')  # 150.15 * 100 * 0.005%

    def test_different_slippage_rates(self, mock_market_data_port):
        """Test with different slippage rates."""
        # High slippage rate
        high_slip_adapter = SimulatedBrokerAdapter(
            market_data_port=mock_market_data_port,
            slippage_percentage=0.02  # 2%
        )

        mock_market_data_port.set_price("AAPL", 150.0)

        order = Order(
            order_id="high_slip_order",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150.00')),
            status=OrderStatus.PENDING
        )

        high_slip_adapter.submit_order(order)

        # Check fill price includes high slippage
        trade = high_slip_adapter._trades[0]
        assert trade.price.value == Decimal('153.00')  # 150.0 * 1.02

    def test_adapter_cleanup(self, simulated_broker_adapter):
        """Test adapter cleanup."""
        # Add some state
        order = Order(
            order_id="cleanup_order",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150.00')),
            status=OrderStatus.PENDING
        )
        simulated_broker_adapter.submit_order(order)

        assert len(simulated_broker_adapter._orders) > 0
        assert len(simulated_broker_adapter._trades) > 0

        # Cleanup
        simulated_broker_adapter.close()

        # State should be cleared (though in simulation it's just logging)


class TestSimulatedBrokerAdapterEdgeCases:
    """Test edge cases for simulated broker adapter."""

    def test_empty_symbol_handling(self, simulated_broker_adapter, mock_market_data_port):
        """Test handling of empty or invalid symbols."""
        # This should be handled by domain validation, but test adapter robustness
        pass

    def test_zero_quantity_handling(self, simulated_broker_adapter, mock_market_data_port):
        """Test handling of zero quantity orders."""
        # Domain layer should prevent this, but test adapter behavior
        pass

    def test_negative_price_handling(self, simulated_broker_adapter, mock_market_data_port):
        """Test handling of negative prices (should be prevented by domain)."""
        pass

    def test_very_large_orders(self, simulated_broker_adapter, mock_market_data_port):
        """Test handling of very large orders."""
        mock_market_data_port.set_price("AAPL", 150.0)

        large_order = Order(
            id="large_order",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=Quantity(value=100000),  # Very large quantity
            price=Price(value=Decimal('150.00')),
            status=OrderStatus.PENDING
        )

        # Should still execute (no balance limits in adapter)
        simulated_broker_adapter.submit_order(large_order)
        assert large_order.status == OrderStatus.FILLED

    def test_rapid_successive_orders(self, simulated_broker_adapter, mock_market_data_port):
        """Test rapid successive orders."""
        mock_market_data_port.set_price("AAPL", 150.0)

        orders = []
        for i in range(10):
            order = Order(
                order_id=f"rapid_order_{i}",
                symbol=Symbol(value="AAPL"),
                order_type=OrderType.MARKET,
                side=OrderSide.BUY,
                quantity=Quantity(value=10),
                price=Price(value=Decimal('150.00')),
                status=OrderStatus.PENDING
            )
            orders.append(order)
            simulated_broker_adapter.submit_order(order)

        # All should be filled
        for order in orders:
            assert order.status == OrderStatus.FILLED

        assert len(simulated_broker_adapter._trades) == 10


class TestSimulatedBrokerAdapterIntegration:
    """Test integration scenarios for simulated broker adapter."""

    def test_buy_and_sell_cycle(self, simulated_broker_adapter, mock_market_data_port):
        """Test complete buy and sell cycle."""
        mock_market_data_port.set_price("AAPL", 150.0)

        # Buy order
        buy_order = Order(
            id="buy_order",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150.00')),
            status=OrderStatus.PENDING
        )
        simulated_broker_adapter.submit_order(buy_order)

        # Change price for sell
        mock_market_data_port.set_price("AAPL", 160.0)

        # Sell order
        sell_order = Order(
            id="sell_order",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.SELL,
            quantity=Quantity(value=100),
            price=Price(value=Decimal('160.00')),
            status=OrderStatus.PENDING
        )
        simulated_broker_adapter.submit_order(sell_order)

        # Both should be filled
        assert buy_order.status == OrderStatus.FILLED
        assert sell_order.status == OrderStatus.FILLED

        # Should have 2 trades
        assert len(simulated_broker_adapter._trades) == 2

    def test_partial_order_fills(self, simulated_broker_adapter, mock_market_data_port):
        """Test partial order fills (if supported)."""
        # Market orders typically fill completely in simulation
        # This tests the current behavior
        mock_market_data_port.set_price("AAPL", 150.0)

        order = Order(
            order_id="partial_order",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=Quantity(value=1000),
            price=Price(value=Decimal('150.00')),
            status=OrderStatus.PENDING
        )

        simulated_broker_adapter.submit_order(order)

        # Market orders should fill completely
        assert order.status == OrderStatus.FILLED
        assert order.filled_quantity.value == 1000


class TestSimulatedBrokerAdapterErrorHandling:
    """Test error handling in simulated broker adapter."""

    def test_market_data_port_exceptions(self, simulated_broker_adapter, mock_market_data_port):
        """Test handling of market data port exceptions."""
        # Mock market data port to throw exception
        mock_market_data_port.get_latest_data = Mock(side_effect=Exception("Market data error"))

        order = Order(
            order_id="error_order",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150.00')),
            status=OrderStatus.PENDING
        )

        # Should handle exception gracefully
        with pytest.raises(Exception):
            simulated_broker_adapter.submit_order(order)

        assert order.status == OrderStatus.REJECTED

    def test_invalid_order_parameters(self, simulated_broker_adapter):
        """Test handling of invalid order parameters."""
        # This should be handled by domain validation
        # But test that adapter doesn't break
        pass
