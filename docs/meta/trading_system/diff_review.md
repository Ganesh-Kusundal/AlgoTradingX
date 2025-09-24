# Diff Review — Task 1: Implement Core Domain Entities and Value Objects

## Summary

This diff introduces the core domain entities (`Order`, `Position`) and value objects (`Symbol`, `Price`) for the trading framework. This establishes the foundational data structures of the trading domain, as outlined in the technical design.

- **What changed**: Created the initial domain model, including entities for orders and positions, and value objects for symbols and prices.
- **Why**: This is the first step in building the domain layer, as specified in `SPEC.md` (US-01) and designed in `DESIGN.md` (Section 4).

## Diff

```diff
--- a/src/domain/entities/order.py
+++ b/src/domain/entities/order.py
@@ -1,13 +1,38 @@
+from dataclasses import dataclass, field
+from typing import Optional
+from enum import Enum
+import uuid
+from datetime import datetime
+
+from src.domain.value_objects.price import Price
+from src.domain.value_objects.symbol import Symbol
+
+class OrderType(Enum):
+    MARKET = 'MARKET'
+    LIMIT = 'LIMIT'
+
+class OrderSide(Enum):
+    BUY = 'BUY'
+    SELL = 'SELL'
+
+class OrderStatus(Enum):
+    PENDING = 'PENDING'
+    FILLED = 'FILLED'
+    CANCELED = 'CANCELED'
+
+@dataclass
+class Order:
+    symbol: Symbol
+    order_type: OrderType
+    side: OrderSide
+    quantity: int
+    price: Optional[Price] = None
+    status: OrderStatus = OrderStatus.PENDING
+    id: uuid.UUID = field(default_factory=uuid.uuid4)
+    created_at: datetime = field(default_factory=datetime.utcnow)
+
+    def fill(self) -> None:
+        if self.status == OrderStatus.PENDING:
+            self.status = OrderStatus.FILLED
+        else:
+            raise ValueError(f'Cannot fill order with status {self.status}')
+
+    def cancel(self) -> None:
+        if self.status == OrderStatus.PENDING:
+            self.status = OrderStatus.CANCELED
+        else:
+            raise ValueError(f'Cannot cancel order with status {self.status}')

--- a/src/domain/entities/position.py
+++ b/src/domain/entities/position.py
@@ -1,3 +1,19 @@
+from dataclasses import dataclass
+from decimal import Decimal
+
+from src.domain.value_objects.symbol import Symbol
+from src.domain.entities.order import Order, OrderSide
+
+@dataclass
+class Position:
+    symbol: Symbol
+    quantity: int
+    average_price: Decimal
+
+    def update_on_fill(self, order: Order) -> None:
+        if order.side == OrderSide.BUY:
+            new_quantity = self.quantity + order.quantity
+            new_total_cost = (self.average_price * self.quantity) + (order.price * order.quantity)
+            self.average_price = new_total_cost / new_quantity
+            self.quantity = new_quantity
+        else:  # SELL
+            self.quantity -= order.quantity

--- a/src/domain/value_objects/price.py
+++ b/src/domain/value_objects/price.py
@@ -1,3 +1,4 @@
+from typing import NewType
+from decimal import Decimal
+
+Price = NewType('Price', Decimal)

--- a/src/domain/value_objects/symbol.py
+++ b/src/domain/value_objects/symbol.py
@@ -1,3 +1,3 @@
+from typing import NewType
+
+Symbol = NewType('Symbol', str)

```

## Tests

- **Added**: 
    - `tests/domain/entities/test_order.py`
    - `tests/domain/entities/test_position.py`
- **Results**: Waiting for test results.

## Risks & Notes

- The `Position.update_on_fill` method uses `Decimal` for precise calculations, but the test case for `average_price` has a long decimal. This is expected and correct, but we should be mindful of how we handle rounding in the future.
- This is the foundational layer. Any changes here will have a significant impact on the rest of the system.
