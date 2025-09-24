#!/usr/bin/env python3
"""
Portfolio Model Tests
"""

import pytest
from decimal import Decimal
import uuid
from src.domains.portfolio.models.portfolio import Portfolio
from src.domains.portfolio.models.position import Position
from src.domains.trading.models.fill import Fill
from src.domains.trading.models.order import OrderSide
from src.shared.value_objects.identifiers import PortfolioId, AccountId, SymbolId, OrderId, FillId
from src.shared.value_objects.money import Money
from src.shared.value_objects.price import Price
from src.shared.value_objects.quantity import Quantity
from datetime import datetime

class TestPortfolio:
    def test_portfolio_creation(self):
        """Test portfolio creation with all required fields"""
        portfolio_id = PortfolioId(uuid.uuid4())
        account_id = AccountId(uuid.uuid4())
        
        portfolio = Portfolio(
            portfolio_id=portfolio_id,
            account_id=account_id
        )
        
        assert portfolio.portfolio_id == portfolio_id
        assert portfolio.account_id == account_id
        assert portfolio.positions == {}
        assert portfolio.cash_balance.amount == Decimal("100000")
        assert portfolio.margin_used.amount == Decimal("0")
        
    def test_apply_fill_buy(self):
        """Test applying buy fill to portfolio"""
        portfolio_id = PortfolioId(uuid.uuid4())
        account_id = AccountId(uuid.uuid4())
        symbol_id = SymbolId(uuid.uuid4())
        order_id = OrderId(uuid.uuid4())
        
        portfolio = Portfolio(
            portfolio_id=portfolio_id,
            account_id=account_id
        )
        
        fill = Fill(
            fill_id=FillId(uuid.uuid4()),
            order_id=order_id,
            quantity=Quantity(value=Decimal("100")),
            price=Price(value=Decimal("100.00")),
            timestamp=datetime.now(),
            execution_id="exec_123"
        )
        
        initial_cash = portfolio.cash_balance.amount
        portfolio.apply_fill(fill, OrderSide.BUY)
        
        # Check that cash balance was reduced
        expected_cash = initial_cash - (Decimal("100") * Decimal("100.00"))
        assert portfolio.cash_balance.amount == expected_cash
        
        # Check that position was created
        assert symbol_id in portfolio.positions
        position = portfolio.positions[symbol_id]
        assert position.quantity.value == Decimal("100")
        assert position.average_price.value == Decimal("100.00")
        
    def test_apply_fill_sell(self):
        """Test applying sell fill to portfolio"""
        portfolio_id = PortfolioId(uuid.uuid4())
        account_id = AccountId(uuid.uuid4())
        symbol_id = SymbolId(uuid.uuid4())
        order_id = OrderId(uuid.uuid4())
        
        # Create portfolio with existing position
        portfolio = Portfolio(
            portfolio_id=portfolio_id,
            account_id=account_id
        )
        
        # Add existing position
        portfolio.positions[symbol_id] = Position(
            symbol_id=symbol_id,
            quantity=Quantity(value=Decimal("100")),
            average_price=Price(value=Decimal("95.00"))
        )
        
        fill = Fill(
            fill_id=FillId(uuid.uuid4()),
            order_id=order_id,
            quantity=Quantity(value=Decimal("50")),
            price=Price(value=Decimal("100.00")),
            timestamp=datetime.now(),
            execution_id="exec_123"
        )
        
        initial_cash = portfolio.cash_balance.amount
        portfolio.apply_fill(fill, OrderSide.SELL)
        
        # Check that cash balance was increased
        expected_cash = initial_cash + (Decimal("50") * Decimal("100.00"))
        assert portfolio.cash_balance.amount == expected_cash
        
        # Check that position was reduced
        position = portfolio.positions[symbol_id]
        assert position.quantity.value == Decimal("50")
        assert position.realized_pnl.amount == Decimal("250.00")  # (100 - 95) * 50
        
    def test_total_exposure(self):
        """Test portfolio total exposure calculation"""
        portfolio_id = PortfolioId(uuid.uuid4())
        account_id = AccountId(uuid.uuid4())
        
        portfolio = Portfolio(
            portfolio_id=portfolio_id,
            account_id=account_id
        )
        
        # Add positions
        symbol1_id = SymbolId(uuid.uuid4())
        symbol2_id = SymbolId(uuid.uuid4())
        
        portfolio.positions[symbol1_id] = Position(
            symbol_id=symbol1_id,
            quantity=Quantity(value=Decimal("100")),
            average_price=Price(value=Decimal("100.00"))
        )
        
        portfolio.positions[symbol2_id] = Position(
            symbol_id=symbol2_id,
            quantity=Quantity(value=Decimal("50")),
            average_price=Price(value=Decimal("50.00"))
        )
        
        # Total exposure = (100 * 100) + (50 * 50) = 10000 + 2500 = 12500
        expected_exposure = Money(amount=Decimal("12500"))
        assert portfolio.total_exposure().amount == expected_exposure.amount
        
    def test_validate_exposure_limit(self):
        """Test portfolio exposure limit validation"""
        portfolio_id = PortfolioId(uuid.uuid4())
        account_id = AccountId(uuid.uuid4())
        
        portfolio = Portfolio(
            portfolio_id=portfolio_id,
            account_id=account_id
        )
        
        # Add positions
        symbol_id = SymbolId(uuid.uuid4())
        portfolio.positions[symbol_id] = Position(
            symbol_id=symbol_id,
            quantity=Quantity(value=Decimal("100")),
            average_price=Price(value=Decimal("100.00"))
        )
        
        # Test with sufficient limit
        sufficient_limit = Money(amount=Decimal("15000"))
        assert portfolio.validate_exposure_limit(sufficient_limit) == True
        
        # Test with insufficient limit
        insufficient_limit = Money(amount=Decimal("5000"))
        assert portfolio.validate_exposure_limit(insufficient_limit) == False