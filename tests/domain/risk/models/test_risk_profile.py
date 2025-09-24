#!/usr/bin/env python3
"""
Risk Profile Model Tests
"""

import pytest
from decimal import Decimal
import uuid
from src.domains.risk.models.risk_profile import RiskProfile, StrategyRiskLimit, SymbolRiskLimit, GlobalRiskLimit, CircuitBreaker
from src.domains.risk.models.risk_decision import RiskDecision
from src.domains.portfolio.models.portfolio import Portfolio
from src.shared.value_objects.identifiers import RiskProfileId, StrategyId, SymbolId, PortfolioId, AccountId
from src.shared.value_objects.money import Money
from src.shared.value_objects.order_draft import OrderDraft

class TestRiskProfile:
    def test_risk_profile_creation(self):
        """Test risk profile creation with all required fields"""
        profile_id = RiskProfileId(uuid.uuid4())
        
        risk_profile = RiskProfile(
            profile_id=profile_id
        )
        
        assert risk_profile.profile_id == profile_id
        assert risk_profile.strategy_limits == {}
        assert risk_profile.symbol_limits == {}
        assert isinstance(risk_profile.global_limits, GlobalRiskLimit)
        assert risk_profile.circuit_breakers == []
        
    def test_authorize_order_approved(self):
        """Test order authorization when approved"""
        profile_id = RiskProfileId(uuid.uuid4())
        strategy_id = StrategyId(uuid.uuid4())
        symbol_id = SymbolId(uuid.uuid4())
        
        risk_profile = RiskProfile(
            profile_id=profile_id
        )
        
        # Create order draft
        order_draft = OrderDraft(
            symbol_id=symbol_id,
            side="BUY",
            quantity=100,
            price=100.0,
            order_type="LIMIT",
            strategy_id=strategy_id,
            signal_id=uuid.uuid4()
        )
        
        # Create portfolio
        portfolio = Portfolio(
            portfolio_id=PortfolioId(uuid.uuid4()),
            account_id=AccountId(uuid.uuid4())
        )
        
        # Authorize order
        decision = risk_profile.authorize_order(order_draft, portfolio)
        
        assert isinstance(decision, RiskDecision)
        assert decision.is_approved == True
        assert decision.approval_id is not None
        assert decision.rejection_reason is None
        assert decision.rule_violated is None
        
    def test_risk_decision_approved(self):
        """Test creating approved risk decision"""
        approval_id = "approval_123"
        decision = RiskDecision.approved(approval_id)
        
        assert isinstance(decision, RiskDecision)
        assert decision.is_approved == True
        assert decision.approval_id == approval_id
        assert decision.rejection_reason is None
        assert decision.rule_violated is None
        
    def test_risk_decision_rejected(self):
        """Test creating rejected risk decision"""
        reason = "Insufficient margin"
        rule = "PORTFOLIO_LEVEL"
        decision = RiskDecision.rejected(reason, rule)
        
        assert isinstance(decision, RiskDecision)
        assert decision.is_approved == False
        assert decision.approval_id is None
        assert decision.rejection_reason == reason
        assert decision.rule_violated == rule
        
    def test_global_risk_limits(self):
        """Test global risk limits configuration"""
        global_limits = GlobalRiskLimit(
            max_daily_loss=Money(amount=Decimal("10000")),
            max_orders_per_minute=10,
            max_gross_exposure=Money(amount=Decimal("500000")),
            max_net_exposure=Money(amount=Decimal("100000"))
        )
        
        assert global_limits.max_daily_loss.amount == Decimal("10000")
        assert global_limits.max_orders_per_minute == 10
        assert global_limits.max_gross_exposure.amount == Decimal("500000")
        assert global_limits.max_net_exposure.amount == Decimal("100000")
        
    def test_circuit_breaker(self):
        """Test circuit breaker functionality"""
        breaker = CircuitBreaker()
        # Test basic circuit breaker structure
        assert breaker is not None