#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Order state machine and idempotent command handling."""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import uuid
import hashlib
import time

# Domain imports
from src.domain.value_objects import TradingSymbol, Price, Quantity, Timestamp
from src.config.constants import TradingConstants


class OrderState(str, Enum):
    """Order states in the lifecycle."""
    NEW = "NEW"
    PENDING_NEW = "PENDING_NEW"
    ACCEPTED = "ACCEPTED"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    FILLED = "FILLED"
    CANCELED = "CANCELED"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"
    PENDING_CANCEL = "PENDING_CANCEL"
    PENDING_REPLACE = "PENDING_REPLACE"


class OrderType(str, Enum):
    """Order types."""
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP = "STOP"
    STOP_LIMIT = "STOP_LIMIT"


class TimeInForce(str, Enum):
    """Time-in-force instructions."""
    DAY = "DAY"
    GTC = "GTC"
    IOC = "IOC"  # Immediate or Cancel
    FOK = "FOK"  # Fill or Kill


@dataclass(frozen=True)
class OrderCommand:
    """Idempotent order command."""
    command_id: str  # Unique command ID
    client_order_id: str  # Strategy-generated order ID
    command_type: str  # "NEW", "CANCEL", "REPLACE"
    timestamp: Timestamp

    # For NEW orders
    symbol: Optional[TradingSymbol] = None
    order_type: Optional[OrderType] = None
    quantity: Optional[Quantity] = None
    side: Optional[str] = None
    price: Optional[Price] = None
    stop_price: Optional[Price] = None
    time_in_force: TimeInForce = TimeInForce.DAY

    # For REPLACE orders
    original_client_order_id: Optional[str] = None
    new_quantity: Optional[Quantity] = None
    new_price: Optional[Price] = None

    def get_hash(self) -> str:
        """Get hash for idempotency checking."""
        content = f"{self.client_order_id}:{self.command_type}:{self.timestamp.to_datetime().isoformat()}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]


@dataclass(frozen=True)
class Order:
    """Production-ready order with full state tracking."""
    client_order_id: str
    symbol: TradingSymbol
    order_type: OrderType
    quantity: Quantity
    side: str  # "BUY" or "SELL"
    price: Optional[Price] = None
    stop_price: Optional[Price] = None
    time_in_force: TimeInForce = TimeInForce.DAY

    # State and tracking
    state: OrderState = OrderState.NEW
    order_id: str = ""  # Exchange/broker assigned
    filled_quantity: Quantity = field(default_factory=lambda: Quantity(0))
    remaining_quantity: Quantity = field(default_factory=lambda: Quantity(0))
    average_fill_price: Optional[Price] = None

    # Timestamps
    created_at: Timestamp = field(default_factory=lambda: Timestamp(datetime.now()))
    updated_at: Timestamp = field(default_factory=lambda: Timestamp(datetime.now()))
    exchange_timestamp: Optional[Timestamp] = None

    # Metadata
    strategy_id: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        """Set remaining quantity if not specified."""
        if self.remaining_quantity.value == 0:
            object.__setattr__(self, 'remaining_quantity', self.quantity)

    def is_complete(self) -> bool:
        """Check if order is fully filled."""
        return self.state == OrderState.FILLED

    def is_active(self) -> bool:
        """Check if order is active (can be filled)."""
        return self.state in [OrderState.ACCEPTED, OrderState.PARTIALLY_FILLED]

    def is_terminal(self) -> bool:
        """Check if order is in terminal state."""
        return self.state in [OrderState.FILLED, OrderState.CANCELED, OrderState.REJECTED, OrderState.EXPIRED]

    def can_be_cancelled(self) -> bool:
        """Check if order can be cancelled."""
        return self.state in [OrderState.NEW, OrderState.PENDING_NEW, OrderState.ACCEPTED, OrderState.PARTIALLY_FILLED]

    def update_state(self, new_state: OrderState, exchange_timestamp: Optional[Timestamp] = None) -> 'Order':
        """Create new order with updated state."""
        return Order(
            client_order_id=self.client_order_id,
            symbol=self.symbol,
            order_type=self.order_type,
            quantity=self.quantity,
            side=self.side,
            price=self.price,
            stop_price=self.stop_price,
            time_in_force=self.time_in_force,
            state=new_state,
            order_id=self.order_id,
            filled_quantity=self.filled_quantity,
            remaining_quantity=self.remaining_quantity,
            average_fill_price=self.average_fill_price,
            created_at=self.created_at,
            updated_at=Timestamp(datetime.now()),
            exchange_timestamp=exchange_timestamp or Timestamp(datetime.now()),
            strategy_id=self.strategy_id,
            metadata=self.metadata
        )


@dataclass(frozen=True)
class Fill:
    """Order fill event."""
    fill_id: str
    order_id: str
    client_order_id: str
    symbol: TradingSymbol
    quantity: Quantity
    price: Price
    timestamp: Timestamp
    side: str
    commission: float = 0.0
    fees: Dict[str, float] = field(default_factory=dict)

    def total_cost(self) -> float:
        """Calculate total cost including commission and fees."""
        return float(self.price.value) * self.quantity.value + self.commission + sum(self.fees.values())


class OrderStateMachine:
    """Manages order state transitions."""

    def __init__(self):
        self._orders: Dict[str, Order] = {}  # client_order_id -> Order
        self._fills: List[Fill] = []
        self._command_history: Dict[str, OrderCommand] = {}  # command_hash -> Command

    def process_command(self, command: OrderCommand) -> Dict[str, Any]:
        """Process an idempotent order command."""
        command_hash = command.get_hash()

        # Check for duplicate command
        if command_hash in self._command_history:
            existing_command = self._command_history[command_hash]
            return {
                'status': 'duplicate',
                'message': 'Command already processed',
                'command_id': existing_command.command_id
            }

        # Store command
        self._command_history[command_hash] = command

        # Process based on command type
        if command.command_type == "NEW":
            return self._handle_new_order(command)
        elif command.command_type == "CANCEL":
            return self._handle_cancel_order(command)
        elif command.command_type == "REPLACE":
            return self._handle_replace_order(command)
        else:
            return {
                'status': 'error',
                'message': f'Unknown command type: {command.command_type}'
            }

    def _handle_new_order(self, command: OrderCommand) -> Dict[str, Any]:
        """Handle new order command."""
        if command.symbol is None or command.quantity is None:
            return {'status': 'error', 'message': 'Missing required fields for new order'}

        # Create order
        order = Order(
            client_order_id=command.client_order_id,
            symbol=command.symbol,
            order_type=command.order_type or OrderType.MARKET,
            quantity=command.quantity,
            side=command.side or "BUY",
            price=command.price,
            stop_price=command.stop_price,
            time_in_force=command.time_in_force,
            order_id=f"ORD_{uuid.uuid4().hex[:8]}",
            strategy_id=command.metadata.get('strategy_id', '')
        )

        # Validate order
        validation_result = self._validate_order(order)
        if not validation_result['valid']:
            return {
                'status': 'rejected',
                'message': validation_result['reason'],
                'order_id': order.order_id
            }

        # Store order
        self._orders[command.client_order_id] = order

        # Transition to pending
        updated_order = order.update_state(OrderState.PENDING_NEW)
        self._orders[command.client_order_id] = updated_order

        return {
            'status': 'accepted',
            'message': 'Order accepted',
            'order_id': order.order_id,
            'client_order_id': command.client_order_id
        }

    def _handle_cancel_order(self, command: OrderCommand) -> Dict[str, Any]:
        """Handle cancel order command."""
        client_order_id = command.metadata.get('client_order_id', '')
        if client_order_id not in self._orders:
            return {
                'status': 'error',
                'message': 'Order not found',
                'client_order_id': client_order_id
            }

        order = self._orders[client_order_id]

        if not order.can_be_cancelled():
            return {
                'status': 'error',
                'message': f'Order cannot be cancelled in state {order.state}',
                'client_order_id': client_order_id
            }

        # Transition to pending cancel
        updated_order = order.update_state(OrderState.PENDING_CANCEL)
        self._orders[client_order_id] = updated_order

        return {
            'status': 'pending_cancel',
            'message': 'Cancel request submitted',
            'client_order_id': client_order_id
        }

    def _handle_replace_order(self, command: OrderCommand) -> Dict[str, Any]:
        """Handle replace order command."""
        client_order_id = command.metadata.get('client_order_id', '')
        if client_order_id not in self._orders:
            return {
                'status': 'error',
                'message': 'Order not found',
                'client_order_id': client_order_id
            }

        order = self._orders[client_order_id]

        # Check if order can be modified
        if order.state not in [OrderState.ACCEPTED, OrderState.PARTIALLY_FILLED]:
            return {
                'status': 'error',
                'message': f'Order cannot be modified in state {order.state}',
                'client_order_id': client_order_id
            }

        # Transition to pending replace
        updated_order = order.update_state(OrderState.PENDING_REPLACE)
        self._orders[client_order_id] = updated_order

        return {
            'status': 'pending_replace',
            'message': 'Replace request submitted',
            'client_order_id': client_order_id
        }

    def _validate_order(self, order: Order) -> Dict[str, Any]:
        """Validate order parameters."""
        # Basic validation
        if order.quantity.value <= 0:
            return {'valid': False, 'reason': 'Quantity must be positive'}

        if order.order_type in [OrderType.LIMIT, OrderType.STOP_LIMIT]:
            if order.price is None:
                return {'valid': False, 'reason': 'Limit price required for limit orders'}

        if order.order_type in [OrderType.STOP, OrderType.STOP_LIMIT]:
            if order.stop_price is None:
                return {'valid': False, 'reason': 'Stop price required for stop orders'}

        return {'valid': True}

    def handle_fill(self, fill: Fill) -> None:
        """Handle order fill event."""
        if fill.client_order_id not in self._orders:
            return  # Fill for unknown order

        order = self._orders[fill.client_order_id]

        # Update fill quantities
        new_filled_quantity = Quantity(order.filled_quantity.value + fill.quantity.value)
        new_remaining_quantity = Quantity(order.quantity.value - new_filled_quantity.value)

        # Calculate average fill price if multiple fills
        if order.filled_quantity.value > 0:
            total_filled_value = float(order.average_fill_price.value) * order.filled_quantity.value
            new_filled_value = float(fill.price.value) * fill.quantity.value
            total_value = total_filled_value + new_filled_value
            total_quantity = order.filled_quantity.value + fill.quantity.value
            avg_price = Price(total_value / total_quantity)
        else:
            avg_price = fill.price

        # Update order state
        new_state = OrderState.PARTIALLY_FILLED if new_remaining_quantity.value > 0 else OrderState.FILLED

        updated_order = Order(
            client_order_id=order.client_order_id,
            symbol=order.symbol,
            order_type=order.order_type,
            quantity=order.quantity,
            side=order.side,
            price=order.price,
            stop_price=order.stop_price,
            time_in_force=order.time_in_force,
            state=new_state,
            order_id=order.order_id,
            filled_quantity=new_filled_quantity,
            remaining_quantity=new_remaining_quantity,
            average_fill_price=avg_price,
            created_at=order.created_at,
            updated_at=Timestamp(datetime.now()),
            exchange_timestamp=fill.timestamp,
            strategy_id=order.strategy_id,
            metadata=order.metadata
        )

        self._orders[fill.client_order_id] = updated_order
        self._fills.append(fill)

    def handle_cancel_confirmation(self, client_order_id: str, timestamp: Timestamp) -> None:
        """Handle cancel confirmation."""
        if client_order_id in self._orders:
            order = self._orders[client_order_id]
            updated_order = order.update_state(OrderState.CANCELED, timestamp)
            self._orders[client_order_id] = updated_order

    def handle_reject(self, client_order_id: str, reason: str, timestamp: Timestamp) -> None:
        """Handle order rejection."""
        if client_order_id in self._orders:
            order = self._orders[client_order_id]
            updated_order = order.update_state(OrderState.REJECTED, timestamp)
            # Add rejection reason to metadata
            updated_order.metadata['rejection_reason'] = reason
            self._orders[client_order_id] = updated_order

    def get_order(self, client_order_id: str) -> Optional[Order]:
        """Get order by client order ID."""
        return self._orders.get(client_order_id)

    def get_all_orders(self) -> List[Order]:
        """Get all orders."""
        return list(self._orders.values())

    def get_active_orders(self) -> List[Order]:
        """Get active orders."""
        return [order for order in self._orders.values() if order.is_active()]

    def get_fills(self) -> List[Fill]:
        """Get all fills."""
        return self._fills.copy()


class CommandDeduplicator:
    """Deduplicates and throttles order commands."""

    def __init__(self, throttle_window_ms: int = 100):
        self.throttle_window_ms = throttle_window_ms
        self._command_history: Dict[str, float] = {}  # command_hash -> timestamp
        self._throttled_commands: Dict[str, int] = {}  # command_hash -> count

    def should_process(self, command: OrderCommand) -> Dict[str, Any]:
        """Check if command should be processed."""
        command_hash = command.get_hash()
        current_time = time.time() * 1000  # milliseconds

        # Check throttle
        if command_hash in self._command_history:
            last_command_time = self._command_history[command_hash]
            if current_time - last_command_time < self.throttle_window_ms:
                self._throttled_commands[command_hash] = self._throttled_commands.get(command_hash, 0) + 1
                return {
                    'should_process': False,
                    'reason': 'throttled',
                    'throttle_count': self._throttled_commands[command_hash]
                }

        # Record command
        self._command_history[command_hash] = current_time

        return {
            'should_process': True,
            'reason': 'new_command'
        }

    def reset_throttle(self, command_hash: str) -> None:
        """Reset throttle for a command."""
        if command_hash in self._command_history:
            del self._command_history[command_hash]
        if command_hash in self._throttled_commands:
            del self._throttled_commands[command_hash]


class OrderValidator:
    """Validates order parameters and constraints."""

    def __init__(self, symbol_info: Dict[str, Any]):
        self.symbol_info = symbol_info

    def validate_new_order(self, order: Order) -> Dict[str, Any]:
        """Validate new order."""
        errors = []

        # Symbol validation
        if order.symbol.symbol not in self.symbol_info:
            errors.append(f"Unknown symbol: {order.symbol.symbol}")

        symbol_info = self.symbol_info.get(order.symbol.symbol, {})

        # Quantity validation
        lot_size = symbol_info.get('lot_size', 1)
        if order.quantity.value % lot_size != 0:
            errors.append(f"Quantity {order.quantity.value} not multiple of lot size {lot_size}")

        # Price validation for limit orders
        if order.order_type == OrderType.LIMIT and order.price:
            tick_size = symbol_info.get('tick_size', 0.01)
            if order.price.value % tick_size != 0:
                errors.append(f"Price {order.price.value} not multiple of tick size {tick_size}")

        # Stop price validation
        if order.order_type in [OrderType.STOP, OrderType.STOP_LIMIT] and order.stop_price:
            if order.stop_price.value % tick_size != 0:
                errors.append(f"Stop price {order.stop_price.value} not multiple of tick size {tick_size}")

        return {
            'valid': len(errors) == 0,
            'errors': errors
        }


# Example usage
if __name__ == "__main__":
    from src.domain.value_objects import TradingSymbol, Price, Quantity, Timestamp
    from datetime import datetime
    from decimal import Decimal

    # Create order state machine
    osm = OrderStateMachine()
    validator = OrderValidator({
        'AXISBANK': {'lot_size': 1, 'tick_size': 0.01},
        'HDFCBANK': {'lot_size': 1, 'tick_size': 0.01}
    })

    # Create new order command
    symbol = TradingSymbol('AXISBANK')
    command = OrderCommand(
        command_id='cmd_123',
        client_order_id='client_123',
        command_type='NEW',
        timestamp=Timestamp(datetime.now()),
        symbol=symbol,
        order_type=OrderType.LIMIT,
        quantity=Quantity(100),
        side='BUY',
        price=Price(Decimal('1100.50')),
        time_in_force=TimeInForce.DAY
    )

    # Process command
    result = osm.process_command(command)
    print(f"Order processing result: {result}")

    # Get order
    order = osm.get_order('client_123')
    if order:
        print(f"Order state: {order.state}")
        print(f"Order ID: {order.order_id}")
        print(f"Is active: {order.is_active()}")

    # Test cancellation
    cancel_command = OrderCommand(
        command_id='cmd_124',
        client_order_id='client_123',
        command_type='CANCEL',
        timestamp=Timestamp(datetime.now()),
        metadata={'client_order_id': 'client_123'}
    )

    cancel_result = osm.process_command(cancel_command)
    print(f"Cancel result: {cancel_result}")

    print("\nOrder State Machine Demo Complete!")
