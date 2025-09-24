"""
Order Service - SOLID Principles Implementation
Follows Single Responsibility Principle and Dependency Inversion Principle
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID
from decimal import Decimal
from datetime import datetime

from src.domain.value_objects import Symbol, Price, Quantity
from src.domain.entities.trading.order import Order, OrderType, OrderSide, OrderStatus
from src.domain.events.trading.simple_trading_events import OrderCreated, OrderFilled, OrderCancelled
from src.shared.interfaces.repository import Repository
from src.shared.events.domain_event import DomainEvent, EventBus


class OrderValidationService(ABC):
    """
    Order validation service interface following Dependency Inversion Principle.
    """
    
    @abstractmethod
    async def validate_order(self, order: Order) -> List[str]:
        """Validate order and return list of validation errors."""
        pass


class OrderPricingService(ABC):
    """
    Order pricing service interface following Dependency Inversion Principle.
    """
    
    @abstractmethod
    async def calculate_fill_price(self, order: Order) -> Price:
        """Calculate fill price for an order."""
        pass


class OrderService:
    """
    Order service following Single Responsibility Principle.
    Handles only order-related business logic.
    """
    
    def __init__(
        self,
        order_repository: Repository[Order],
        validation_service: OrderValidationService,
        pricing_service: OrderPricingService,
        event_bus: EventBus
    ):
        self._order_repository = order_repository
        self._validation_service = validation_service
        self._pricing_service = pricing_service
        self._event_bus = event_bus

    async def create_order(
        self,
        symbol: Symbol,
        order_type: OrderType,
        side: OrderSide,
        quantity: Quantity,
        price: Optional[Price] = None
    ) -> Order:
        """
        Create a new order following business rules.
        """
        # Create order entity
        order = Order(
            symbol=symbol,
            order_type=order_type,
            side=side,
            quantity=quantity,
            price=price
        )

        # Validate order
        validation_errors = await self._validation_service.validate_order(order)
        if validation_errors:
            raise ValueError(f"Order validation failed: {', '.join(validation_errors)}")

        # Save order
        saved_order = await self._order_repository.save(order)

        # Publish domain event
        order_created_event = OrderCreated(
            symbol=symbol,
            order_type=order_type.value,
            side=side.value,
            quantity=quantity,
            price=price or Price(Decimal('0'))
        )
        await self._event_bus.publish(order_created_event)

        return saved_order

    async def fill_order(self, order_id: UUID) -> Order:
        """
        Fill an order following business rules.
        """
        # Get order
        order = await self._order_repository.find_by_id(order_id)
        if not order:
            raise ValueError(f"Order {order_id} not found")

        if order.status != OrderStatus.PENDING:
            raise ValueError(f"Cannot fill order with status {order.status}")

        # Calculate fill price
        fill_price = await self._pricing_service.calculate_fill_price(order)

        # Update order
        order.fill()
        updated_order = await self._order_repository.save(order)

        # Publish domain event
        order_filled_event = OrderFilled(
            symbol=order.symbol,
            quantity=order.quantity,
            fill_price=fill_price,
            fill_time=datetime.utcnow()
        )
        await self._event_bus.publish(order_filled_event)

        return updated_order

    async def cancel_order(self, order_id: UUID, reason: str = "User requested") -> Order:
        """
        Cancel an order following business rules.
        """
        # Get order
        order = await self._order_repository.find_by_id(order_id)
        if not order:
            raise ValueError(f"Order {order_id} not found")

        if order.status != OrderStatus.PENDING:
            raise ValueError(f"Cannot cancel order with status {order.status}")

        # Update order
        order.cancel()
        updated_order = await self._order_repository.save(order)

        # Publish domain event
        order_cancelled_event = OrderCancelled(
            symbol=order.symbol,
            reason=reason
        )
        await self._event_bus.publish(order_cancelled_event)

        return updated_order

    async def get_orders_by_symbol(self, symbol: Symbol) -> List[Order]:
        """
        Get all orders for a symbol.
        """
        # This would typically use a specialized query method
        # For now, we'll get all orders and filter
        all_orders = await self._order_repository.find_all()
        return [order for order in all_orders if order.symbol == symbol]

    async def get_pending_orders(self) -> List[Order]:
        """
        Get all pending orders.
        """
        all_orders = await self._order_repository.find_all()
        return [order for order in all_orders if order.status == OrderStatus.PENDING]