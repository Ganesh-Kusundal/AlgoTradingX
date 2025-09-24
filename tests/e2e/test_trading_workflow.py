#!/usr/bin/env python3
"""
Trading Workflow E2E Tests
"""

import pytest
from unittest.mock import Mock, patch
import uuid
from datetime import datetime
from decimal import Decimal

# Import domain models
from src.domains.trading.models.order import Order, OrderState, OrderType, OrderSide
from src.domains.trading.models.fill import Fill
from src.domains.portfolio.models.portfolio import Portfolio
from src.domains.portfolio.models.position import Position
from src.domains.risk.models.risk_profile import RiskProfile
from src.domains.market_data.models.symbol import Symbol, TradingStatus
from src.domains.market_data.models.session_calendar import SessionCalendar

# Import value objects
from src.shared.value_objects.identifiers import OrderId, SymbolId, PortfolioId, AccountId, FillId
from src.shared.value_objects.price import Price
from src.shared.value_objects.quantity import Quantity
from src.shared.value_objects.money import Money

class TestTradingWorkflow:
    def setup_method(self):
        """Setup test data"""
        self.symbol_id = SymbolId(uuid.uuid4())
        self.order_id = OrderId(uuid.uuid4())
        self.portfolio_id = PortfolioId(uuid.uuid4())
        self.account_id = AccountId(uuid.uuid4())
        self.fill_id = FillId(uuid.uuid4())
        
    def test_complete_buy_workflow(self):
        """Test complete buy order workflow from placement to fill"""
        # 1. Create symbol
        session_calendar = SessionCalendar()
        symbol = Symbol(
            symbol_id=self.symbol_id,
            exchange_symbol="RELIANCE-EQ",
            lot_size=1,
            tick_size=Decimal("0.05"),
            trading_status=TradingStatus.ACTIVE,
            session_calendar=session_calendar
        )
        
        # 2. Create portfolio
        portfolio = Portfolio(
            portfolio_id=self.portfolio_id,
            account_id=self.account_id
        )
        
        # 3. Create risk profile
        risk_profile = RiskProfile(
            profile_id=uuid.uuid4()
        )
        
        # 4. Create order
        order = Order(
            order_id=self.order_id,
            symbol_id=self.symbol_id,
            side=OrderSide.BUY,
            quantity=Quantity(value=Decimal("100")),
            price=Price(value=Decimal("100.00")),
            order_type=OrderType.LIMIT
        )
        
        # 5. Risk authorization (simplified)
        order.risk_approvals.add("approved_123")
        
        # 6. Order state transition to ACKNOWLEDGED (simulated)
        order.state = OrderState.ACKNOWLEDGED
        
        # 7. Create fill
        fill = Fill(
            fill_id=self.fill_id,
            order_id=self.order_id,
            quantity=Quantity(value=Decimal("100")),
            price=Price(value=Decimal("100.00")),
            timestamp=datetime.now(),
            execution_id="exec_123"
        )
        
        # 8. Apply fill to order
        order.apply_fill(fill)
        
        # 9. Apply fill to portfolio
        portfolio.apply_fill(fill, OrderSide.BUY)
        
        # Assertions
        assert order.state == OrderState.FILLED
        assert order.filled_quantity.value == Decimal("100")
        assert order.average_fill_price.value == Decimal("100.00")
        
        assert self.symbol_id in portfolio.positions
        position = portfolio.positions[self.symbol_id]
        assert position.quantity.value == Decimal("100")
        assert position.average_price.value == Decimal("100.00")
        
        # Check cash balance was reduced
        expected_cash = Decimal("100000") - (Decimal("100") * Decimal("100.00"))
        assert portfolio.cash_balance.amount == expected_cash
        
    def test_complete_sell_workflow(self):
        """Test complete sell order workflow from placement to fill"""
        # 1. Create portfolio with existing position
        portfolio = Portfolio(
            portfolio_id=self.portfolio_id,
            account_id=self.account_id
        )
        
        # Add existing position
        portfolio.positions[self.symbol_id] = Position(
            symbol_id=self.symbol_id,
            quantity=Quantity(value=Decimal("100")),
            average_price=Price(value=Decimal("95.00"))
        )
        
        # 2. Create order
        order = Order(
            order_id=self.order_id,
            symbol_id=self.symbol_id,
            side=OrderSide.SELL,
            quantity=Quantity(value=Decimal("50")),
            price=Price(value=Decimal("100.00")),
            order_type=OrderType.LIMIT
        )
        
        # 3. Risk authorization (simplified)
        order.risk_approvals.add("approved_123")
        
        # 4. Order state transition to ACKNOWLEDGED (simulated)
        order.state = OrderState.ACKNOWLEDGED
        
        # 5. Create fill
        fill = Fill(
            fill_id=self.fill_id,
            order_id=self.order_id,
            quantity=Quantity(value=Decimal("50")),
            price=Price(value=Decimal("100.00")),
            timestamp=datetime.now(),
            execution_id="exec_123"
        )
        
        # 6. Apply fill to order
        order.apply_fill(fill)
        
        # 7. Apply fill to portfolio
        portfolio.apply_fill(fill, OrderSide.SELL)
        
        # Assertions
        assert order.state == OrderState.FILLED
        assert order.filled_quantity.value == Decimal("50")
        assert order.average_fill_price.value == Decimal("100.00")
        
        # Check position was reduced
        position = portfolio.positions[self.symbol_id]
        assert position.quantity.value == Decimal("50")
        assert position.realized_pnl.amount == Decimal("250.00")  # (100 - 95) * 50
        
        # Check cash balance was increased
        expected_cash = Decimal("100000") + (Decimal("50") * Decimal("100.00"))
        assert portfolio.cash_balance.amount == expected_cash