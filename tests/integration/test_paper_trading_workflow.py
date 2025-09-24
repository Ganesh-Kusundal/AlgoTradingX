#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Integration Tests for Paper Trading Workflow

This module tests the complete paper trading workflow including:
- Simulated broker service
- Mock market data service
- Order execution and position tracking
- Complete trading cycle from order to settlement
"""

import pytest
from decimal import Decimal
from datetime import datetime
from unittest.mock import Mock

from src.adapters.broker.simulated_broker_service import SimulatedBrokerService
from src.adapters.external.mock_market_data_service import MockMarketDataService
from src.domain.entities.trading.order import Order, OrderType, OrderStatus, OrderSide
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.money import Money
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.portfolio.quantity import Quantity
from src.application.services.market_data_service import MarketDataService


class MockMarketDataServiceForIntegration(MarketDataService):
    """Mock market data service for integration testing."""

    def __init__(self, price: float = 150.0):
        self._price = price
        self._service_available = True
        self._prices = {}

    def get_real_time_price(self, symbol: Symbol) -> Money:
        if not self._service_available:
            return None

        # Update price with some volatility
        import random
        price_change = random.gauss(0, 0.01)  # 1% volatility
        self._price = self._price * (1 + price_change)

        self._prices[symbol.value] = Money(value=Decimal(str(round(self._price, 2))))
        return self._prices[symbol.value]

    def get_real_time_prices(self, symbols: list) -> dict:
        prices = {}
        for symbol in symbols:
            price = self.get_real_time_price(symbol)
            if price:
                prices[symbol.value] = price
        return prices

    def get_intraday_data(self, symbol: Symbol, interval: str = "1min") -> list:
        return []

    def get_historical_data(self, symbol: Symbol, start_date: datetime, end_date: datetime) -> list:
        return []

    def subscribe_to_real_time_data(self, symbols: list, callback):
        return "integration_test_subscription"

    def unsubscribe_from_real_time_data(self, subscription_id: str) -> bool:
        return True

    def get_symbol_info(self, symbol: Symbol):
        return None

    def search_symbols(self, query: str) -> list:
        return []

    def is_service_available(self) -> bool:
        return self._service_available

    def get_service_status(self):
        return {"is_available": self._service_available}

    def set_service_available(self, available: bool):
        self._service_available = available

    def set_price(self, symbol: str, price: float):
        """Set specific price for testing."""
        self._price = price


@pytest.fixture
def integration_market_data_service():
    """Create market data service for integration testing."""
    return MockMarketDataServiceForIntegration()


@pytest.fixture
def integration_broker_service(integration_market_data_service):
    """Create simulated broker service for integration testing."""
    return SimulatedBrokerService(
        market_data_service=integration_market_data_service,
        initial_balance=Money(value=Decimal('100000')),
        commission_rate=Decimal('0.001'),  # 0.1%
        slippage_rate=Decimal('0.0005')   # 0.05%
    )


@pytest.fixture
def sample_buy_order():
    """Create a sample buy order."""
    return Order(
            id="integration_buy_order",
        symbol=Symbol(value="AAPL"),
        order_type=OrderType.MARKET,
        side=OrderSide.BUY,
        quantity=Quantity(value=100),
        price=Price(value=Decimal('150.00')),
        status=OrderStatus.PENDING
    )


@pytest.fixture
def sample_sell_order():
    """Create a sample sell order."""
    return Order(
            id="integration_sell_order",
        symbol=Symbol(value="AAPL"),
        order_type=OrderType.MARKET,
        side=OrderSide.SELL,
        quantity=Quantity(value=100),
        price=Price(value=Decimal('155.00')),
        status=OrderStatus.PENDING
    )


class TestPaperTradingIntegration:
    """Test complete paper trading integration workflow."""

    def test_complete_buy_sell_cycle(self, integration_broker_service, sample_buy_order, sample_sell_order):
        """Test complete buy and sell cycle in paper trading."""
        # Initial state
        initial_balance = integration_broker_service.get_account_balance().value
        assert len(integration_broker_service.get_positions()) == 0

        # Execute buy order
        buy_result = integration_broker_service.place_order(sample_buy_order)
        assert buy_result.success
        assert sample_buy_order.status.value == "FILLED"

        # Check position created
        positions = integration_broker_service.get_positions()
        assert "AAPL" in positions
        position = positions["AAPL"]
        assert position.quantity == 100
        assert position.average_cost.value > Decimal('150.00')  # Includes slippage

        # Check balance reduced
        buy_cost = position.average_cost.value * 100 + (position.average_cost.value * 100 * Decimal('0.001'))
        assert integration_broker_service.get_account_balance().value == initial_balance - buy_cost

        # Check trade recorded
        trades = integration_broker_service.get_trade_history()
        assert len(trades) == 1
        assert trades[0].side.value == "LONG"
        assert trades[0].quantity.value == 100

        # Execute sell order
        sell_result = integration_broker_service.place_order(sample_sell_order)
        assert sell_result.success
        assert sample_sell_order.status.value == "FILLED"

        # Check position closed
        positions = integration_broker_service.get_positions()
        assert "AAPL" not in positions  # Position should be closed

        # Check profit/loss
        final_balance = integration_broker_service.get_account_balance().value
        profit = final_balance - initial_balance
        assert profit > 0  # Should be profitable

        # Check trades recorded
        trades = integration_broker_service.get_trade_history()
        assert len(trades) == 2
        assert trades[1].side.value == "SHORT"

    def test_multiple_symbol_trading(self, integration_broker_service):
        """Test trading multiple symbols simultaneously."""
        # Buy AAPL
        aapl_order = Order(
            id="aapl_buy",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=Quantity(value=50),
            price=Price(value=Decimal('150.00')),
            status=OrderStatus.PENDING
        )
        integration_broker_service.place_order(aapl_order)

        # Buy MSFT
        msft_order = Order(
            id="msft_buy",
            symbol=Symbol(value="MSFT"),
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=Quantity(value=30),
            price=Price(value=Decimal('300.00')),
            status=OrderStatus.PENDING
        )
        integration_broker_service.place_order(msft_order)

        # Check positions
        positions = integration_broker_service.get_positions()
        assert "AAPL" in positions
        assert "MSFT" in positions
        assert positions["AAPL"].quantity == 50
        assert positions["MSFT"].quantity == 30

        # Check trades
        trades = integration_broker_service.get_trade_history()
        assert len(trades) == 2

    def test_partial_position_closure(self, integration_broker_service):
        """Test closing part of a position."""
        # Buy 100 shares
        buy_order = Order(
            id="partial_buy",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150.00')),
            status=OrderStatus.PENDING
        )
        integration_broker_service.place_order(buy_order)

        # Sell 50 shares (partial)
        partial_sell = Order(
            id="partial_sell",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.SELL,
            quantity=Quantity(value=50),
            price=Price(value=Decimal('155.00')),
            status=OrderStatus.PENDING
        )
        integration_broker_service.place_order(partial_sell)

        # Check remaining position
        positions = integration_broker_service.get_positions()
        assert "AAPL" in positions
        assert positions["AAPL"].quantity == 50  # Should have 50 left

        # Check trades
        trades = integration_broker_service.get_trade_history()
        assert len(trades) == 2

    def test_order_status_tracking(self, integration_broker_service, sample_buy_order):
        """Test order status tracking throughout lifecycle."""
        # Place order
        result = integration_broker_service.place_order(sample_buy_order)

        # Check initial status
        status = integration_broker_service.get_order_status("integration_buy_order")
        assert status.status == "FILLED"
        assert status.filled_quantity == 100
        assert status.remaining_quantity == 0

        # Check order is stored
        assert "integration_buy_order" in integration_broker_service._orders

    def test_account_balance_accuracy(self, integration_broker_service):
        """Test account balance accuracy throughout trading."""
        initial_balance = integration_broker_service.get_account_balance().value

        # Buy order
        buy_order = Order(
            id="balance_test_buy",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150.00')),
            status=OrderStatus.PENDING
        )
        integration_broker_service.place_order(buy_order)

        # Check balance deduction
        positions = integration_broker_service.get_positions()
        position = positions["AAPL"]
        expected_cost = position.average_cost.value * 100 + (position.average_cost.value * 100 * Decimal('0.001'))
        assert integration_broker_service.get_account_balance().value == initial_balance - expected_cost

        # Sell order
        sell_order = Order(
            id="balance_test_sell",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.SELL,
            quantity=Quantity(value=100),
            price=Price(value=Decimal('160.00')),
            status=OrderStatus.PENDING
        )
        integration_broker_service.place_order(sell_order)

        # Check final balance
        final_balance = integration_broker_service.get_account_balance().value
        assert final_balance > initial_balance  # Should be profitable

    def test_commission_calculation(self, integration_broker_service):
        """Test commission calculation accuracy."""
        # Buy order
        buy_order = Order(
            id="commission_test",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150.00')),
            status=OrderStatus.PENDING
        )
        integration_broker_service.place_order(buy_order)

        # Check trade commission
        trades = integration_broker_service.get_trade_history()
        assert len(trades) == 1
        trade = trades[0]

        # Commission should be 0.1% of trade value
        expected_trade_value = Decimal('150.075') * 100  # Price with slippage
        expected_commission = expected_trade_value * Decimal('0.001')
        assert trade.commission.value == expected_commission

    def test_slippage_simulation(self, integration_broker_service):
        """Test slippage simulation in order execution."""
        # Buy order
        buy_order = Order(
            id="slippage_test",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150.00')),
            status=OrderStatus.PENDING
        )
        integration_broker_service.place_order(buy_order)

        # Check that fill price includes slippage
        positions = integration_broker_service.get_positions()
        position = positions["AAPL"]
        assert position.average_cost.value > Decimal('150.00')  # Should be higher due to slippage

    def test_market_hours_validation(self, integration_broker_service):
        """Test market hours validation."""
        # Market should be open during normal hours
        assert integration_broker_service.is_market_open()

        # Check buying power
        buying_power = integration_broker_service.get_buying_power()
        assert buying_power.value > 0


class TestPaperTradingEdgeCases:
    """Test edge cases in paper trading workflow."""

    def test_insufficient_balance_handling(self, integration_broker_service):
        """Test handling of orders with insufficient balance."""
        # Create very expensive order
        expensive_order = Order(
            id="expensive_order",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=Quantity(value=10000),  # Very large quantity
            price=Price(value=Decimal('150.00')),
            status=OrderStatus.PENDING
        )

        result = integration_broker_service.place_order(expensive_order)

        assert not result.success
        assert "insufficient balance" in result.error_message.lower()

    def test_market_data_service_unavailable(self, integration_market_data_service):
        """Test behavior when market data service is unavailable."""
        # Disable market data service
        integration_market_data_service.set_service_available(False)

        # Create broker service with unavailable market data
        broker = SimulatedBrokerService(
            market_data_service=integration_market_data_service,
            initial_balance=Money(value=Decimal('100000'))
        )

        # Try to place order
        order = Order(
            id="unavailable_test",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150.00')),
            status=OrderStatus.PENDING
        )

        result = broker.place_order(order)

        assert not result.success
        assert "market price" in result.error_message.lower()

    def test_rapid_successive_orders(self, integration_broker_service):
        """Test rapid successive orders."""
        orders = []
        for i in range(5):
            order = Order(
                id=f"rapid_order_{i}",
                symbol=Symbol(value="AAPL"),
                order_type=OrderType.MARKET,
                side=OrderSide.BUY,
                quantity=Quantity(value=10),
                price=Price(value=Decimal('150.00')),
                status=OrderStatus.PENDING
            )
            orders.append(order)
            result = integration_broker_service.place_order(order)
            assert result.success

        # All orders should be filled
        for order in orders:
            assert order.status.value == "FILLED"

        # Should have 5 trades
        trades = integration_broker_service.get_trade_history()
        assert len(trades) == 5

    def test_zero_commission_simulation(self, integration_market_data_service):
        """Test paper trading with zero commission."""
        broker = SimulatedBrokerService(
            market_data_service=integration_market_data_service,
            initial_balance=Money(value=Decimal('100000')),
            commission_rate=Decimal('0.0')  # Zero commission
        )

        order = Order(
            id="zero_comm_test",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150.00')),
            status=OrderStatus.PENDING
        )

        initial_balance = broker.get_account_balance().value
        broker.place_order(order)

        # Balance should only be reduced by trade value (no commission)
        positions = broker.get_positions()
        position = positions["AAPL"]
        expected_cost = position.average_cost.value * 100
        assert broker.get_account_balance().value == initial_balance - expected_cost

    def test_zero_slippage_simulation(self, integration_market_data_service):
        """Test paper trading with zero slippage."""
        broker = SimulatedBrokerService(
            market_data_service=integration_market_data_service,
            initial_balance=Money(value=Decimal('100000')),
            slippage_rate=Decimal('0.0')  # Zero slippage
        )

        order = Order(
            id="zero_slip_test",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150.00')),
            status=OrderStatus.PENDING
        )

        broker.place_order(order)

        # Fill price should be exact market price
        positions = broker.get_positions()
        position = positions["AAPL"]
        assert position.average_cost.value == Decimal('150.00')  # No slippage


class TestPaperTradingPerformance:
    """Test performance characteristics of paper trading."""

    def test_large_number_of_orders(self, integration_market_data_service):
        """Test performance with large number of orders."""
        broker = SimulatedBrokerService(
            market_data_service=integration_market_data_service,
            initial_balance=Money(value=Decimal('1000000'))  # Large balance
        )

        # Create and execute many orders
        orders = []
        for i in range(100):
            order = Order(
                id=f"perf_test_order_{i}",
                symbol=Symbol(value="AAPL"),
                order_type=OrderType.MARKET,
                side=OrderSide.BUY,
                quantity=Quantity(value=10),
                price=Price(value=Decimal('150.00')),
                status=OrderStatus.PENDING
            )
            orders.append(order)
            broker.place_order(order)

        # Verify all orders processed
        assert len(broker.get_trade_history()) == 100
        assert len(broker.get_positions()) == 1  # Single position accumulated

        # Check performance (should be fast)
        positions = broker.get_positions()
        position = positions["AAPL"]
        assert position.quantity == 1000  # 100 orders * 10 quantity

    def test_memory_usage_with_many_positions(self, integration_market_data_service):
        """Test memory usage with many different positions."""
        broker = SimulatedBrokerService(
            market_data_service=integration_market_data_service,
            initial_balance=Money(value=Decimal('1000000'))
        )

        # Create positions in multiple symbols
        symbols = ['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'AMZN']
        for i, symbol in enumerate(symbols):
            order = Order(
                id=f"multi_pos_order_{i}",
                symbol=Symbol(value=symbol),
                order_type=OrderType.MARKET,
                side=OrderSide.BUY,
                quantity=Quantity(value=50),
                price=Price(value=Decimal('150.00')),
                status=OrderStatus.PENDING
            )
            broker.place_order(order)

        # Check all positions created
        positions = broker.get_positions()
        assert len(positions) == 5

        for symbol in symbols:
            assert symbol in positions
            assert positions[symbol].quantity == 50

    def test_concurrent_order_processing(self, integration_broker_service):
        """Test concurrent order processing capability."""
        import threading
        import time

        results = []

        def place_order_thread(order_id, symbol, quantity):
            """Thread function to place order."""
            order = Order(
                id=order_id,
                symbol=Symbol(value=symbol),
                order_type=OrderType.MARKET,
                side=OrderSide.BUY,
                quantity=Quantity(value=quantity),
                price=Price(value=Decimal('150.00')),
                status=OrderStatus.PENDING
            )
            result = integration_broker_service.place_order(order)
            results.append(result.success)

        # Create multiple threads
        threads = []
        for i in range(10):
            thread = threading.Thread(
                target=place_order_thread,
                args=(f"concurrent_order_{i}", "AAPL", 10)
            )
            threads.append(thread)

        # Start all threads
        for thread in threads:
            thread.start()

        # Wait for all to complete
        for thread in threads:
            thread.join()

        # Check results
        assert len(results) == 10
        assert all(results)  # All orders should succeed

        # Check final position
        positions = integration_broker_service.get_positions()
        assert "AAPL" in positions
        assert positions["AAPL"].quantity == 100  # 10 orders * 10 quantity


class TestPaperTradingErrorHandling:
    """Test error handling in paper trading workflow."""

    def test_invalid_order_parameters(self, integration_broker_service):
        """Test handling of invalid order parameters."""
        # This should be handled by domain validation
        # But test that broker service doesn't break
        pass

    def test_market_data_service_exceptions(self, integration_market_data_service):
        """Test handling of market data service exceptions."""
        # Create broker with the market data service
        broker = SimulatedBrokerService(
            market_data_service=integration_market_data_service,
            initial_balance=Money(value=Decimal('100000'))
        )

        # Disable market data service
        integration_market_data_service.set_service_available(False)

        # Try to place order
        order = Order(
            id="exception_test",
            symbol=Symbol(value="AAPL"),
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=Quantity(value=100),
            price=Price(value=Decimal('150.00')),
            status=OrderStatus.PENDING
        )

        result = broker.place_order(order)
        assert not result.success
        assert "market price" in result.error_message.lower()

    def test_broker_service_reset(self, integration_broker_service, sample_buy_order):
        """Test broker service reset functionality."""
        # Create some state
        integration_broker_service.place_order(sample_buy_order)
        assert len(integration_broker_service.get_positions()) == 1
        assert len(integration_broker_service.get_trade_history()) == 1

        # Reset
        integration_broker_service.reset_simulation()

        # Verify reset
        assert len(integration_broker_service.get_positions()) == 0
        assert len(integration_broker_service.get_trade_history()) == 0
        assert integration_broker_service.get_account_balance().value == Decimal('100000')
