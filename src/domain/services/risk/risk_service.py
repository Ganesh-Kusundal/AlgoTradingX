"""
Risk Service - SOLID Principles Implementation
Follows Single Responsibility Principle and Dependency Inversion Principle
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Tuple
from uuid import UUID
from decimal import Decimal
from datetime import datetime, timedelta

from src.domain.value_objects import Symbol, Money
from src.domain.entities.risk.risk_profile import RiskProfile
from src.domain.entities.risk.risk_limits import RiskLimits
from src.domain.events.risk.simple_risk_events import (
    RiskLimitExceeded, RiskAlertTriggered, RiskMetricsUpdated, CircuitBreakerTriggered
)
from src.shared.interfaces.repository import Repository
from src.shared.events.domain_event import EventBus


class RiskCalculationService(ABC):
    """
    Risk calculation service interface following Dependency Inversion Principle.
    """
    
    @abstractmethod
    async def calculate_var(self, returns: List[Decimal], confidence_level: Decimal) -> Money:
        """Calculate Value at Risk."""
        pass

    @abstractmethod
    async def calculate_max_drawdown(self, portfolio_values: List[Money]) -> Money:
        """Calculate maximum drawdown."""
        pass

    @abstractmethod
    async def calculate_sharpe_ratio(self, returns: List[Decimal], risk_free_rate: Decimal) -> Decimal:
        """Calculate Sharpe ratio."""
        pass


class MarketDataService(ABC):
    """
    Market data service interface following Dependency Inversion Principle.
    """
    
    @abstractmethod
    async def get_historical_returns(self, symbol: Symbol, days: int) -> List[Decimal]:
        """Get historical returns for risk calculation."""
        pass

    @abstractmethod
    async def get_portfolio_returns(self, portfolio_id: UUID, days: int) -> List[Decimal]:
        """Get portfolio returns for risk calculation."""
        pass


class RiskService:
    """
    Risk service following Single Responsibility Principle.
    Handles only risk-related business logic.
    """
    
    def __init__(
        self,
        risk_profile_repository: Repository[RiskProfile],
        risk_limits_repository: Repository[RiskLimits],
        risk_calculation_service: RiskCalculationService,
        market_data_service: MarketDataService,
        event_bus: EventBus
    ):
        self._risk_profile_repository = risk_profile_repository
        self._risk_limits_repository = risk_limits_repository
        self._risk_calculation_service = risk_calculation_service
        self._market_data_service = market_data_service
        self._event_bus = event_bus

    async def create_risk_profile(self, portfolio_id: UUID, risk_tolerance: str) -> RiskProfile:
        """
        Create a risk profile for a portfolio.
        """
        risk_profile = RiskProfile(
            portfolio_id=portfolio_id,
            risk_tolerance=risk_tolerance,
            created_at=datetime.utcnow()
        )

        saved_profile = await self._risk_profile_repository.save(risk_profile)
        return saved_profile

    async def set_risk_limits(
        self,
        portfolio_id: UUID,
        max_position_size: Decimal,
        max_portfolio_exposure: Decimal,
        daily_loss_limit: Money,
        var_limit: Money
    ) -> RiskLimits:
        """
        Set risk limits for a portfolio.
        """
        risk_limits = RiskLimits(
            portfolio_id=portfolio_id,
            max_position_size=max_position_size,
            max_portfolio_exposure=max_portfolio_exposure,
            daily_loss_limit=daily_loss_limit,
            var_limit=var_limit,
            created_at=datetime.utcnow()
        )

        saved_limits = await self._risk_limits_repository.save(risk_limits)
        return saved_limits

    async def validate_position_size(
        self,
        portfolio_id: UUID,
        symbol: Symbol,
        position_value: Money,
        portfolio_value: Money
    ) -> Tuple[bool, List[str]]:
        """
        Validate position size against risk limits.
        Returns (is_valid, list_of_violations).
        """
        # Get risk limits
        risk_limits = await self._get_risk_limits(portfolio_id)
        if not risk_limits:
            return True, []  # No limits set

        violations = []

        # Check position size limit
        position_size_ratio = position_value.value / portfolio_value.value
        if position_size_ratio > risk_limits.max_position_size:
            violations.append(f"Position size {position_size_ratio:.2%} exceeds limit {risk_limits.max_position_size:.2%}")
            
            # Publish risk limit exceeded event
            risk_limit_exceeded_event = RiskLimitExceeded(
                risk_type="position_size",
                current_value=position_size_ratio,
                limit_value=risk_limits.max_position_size,
                portfolio_id=str(portfolio_id),
                symbol=symbol
            )
            await self._event_bus.publish(risk_limit_exceeded_event)

        return len(violations) == 0, violations

    async def validate_portfolio_exposure(
        self,
        portfolio_id: UUID,
        total_exposure: Money,
        portfolio_value: Money
    ) -> Tuple[bool, List[str]]:
        """
        Validate portfolio exposure against risk limits.
        """
        risk_limits = await self._get_risk_limits(portfolio_id)
        if not risk_limits:
            return True, []

        violations = []

        # Check portfolio exposure limit
        exposure_ratio = total_exposure.value / portfolio_value.value
        if exposure_ratio > risk_limits.max_portfolio_exposure:
            violations.append(f"Portfolio exposure {exposure_ratio:.2%} exceeds limit {risk_limits.max_portfolio_exposure:.2%}")
            
            # Publish risk limit exceeded event
            risk_limit_exceeded_event = RiskLimitExceeded(
                risk_type="portfolio_exposure",
                current_value=exposure_ratio,
                limit_value=risk_limits.max_portfolio_exposure,
                portfolio_id=str(portfolio_id)
            )
            await self._event_bus.publish(risk_limit_exceeded_event)

        return len(violations) == 0, violations

    async def calculate_risk_metrics(self, portfolio_id: UUID) -> Dict[str, any]:
        """
        Calculate comprehensive risk metrics for a portfolio.
        """
        # Get historical returns
        returns = await self._market_data_service.get_portfolio_returns(portfolio_id, days=252)
        
        if len(returns) < 30:  # Need minimum data for calculations
            return {"error": "Insufficient data for risk calculations"}

        # Calculate metrics
        var_95 = await self._risk_calculation_service.calculate_var(returns, Decimal('0.95'))
        var_99 = await self._risk_calculation_service.calculate_var(returns, Decimal('0.99'))
        sharpe_ratio = await self._risk_calculation_service.calculate_sharpe_ratio(returns, Decimal('0.02'))

        # Get portfolio values for drawdown calculation
        portfolio_values = await self._get_portfolio_values(portfolio_id, days=252)
        max_drawdown = await self._risk_calculation_service.calculate_max_drawdown(portfolio_values)

        metrics = {
            'portfolio_id': str(portfolio_id),
            'var_95': float(var_95.value),
            'var_99': float(var_99.value),
            'max_drawdown': float(max_drawdown.value),
            'sharpe_ratio': float(sharpe_ratio),
            'calculated_at': datetime.utcnow().isoformat()
        }

        # Publish risk metrics updated event
        risk_metrics_updated_event = RiskMetricsUpdated(
            portfolio_id=str(portfolio_id),
            var_95=var_95,
            var_99=var_99,
            max_drawdown=max_drawdown,
            sharpe_ratio=sharpe_ratio
        )
        await self._event_bus.publish(risk_metrics_updated_event)

        return metrics

    async def check_circuit_breaker(
        self,
        portfolio_id: UUID,
        daily_pnl: Money,
        portfolio_value: Money
    ) -> bool:
        """
        Check if circuit breaker should be triggered.
        """
        risk_limits = await self._get_risk_limits(portfolio_id)
        if not risk_limits:
            return False

        # Check daily loss limit
        loss_ratio = abs(daily_pnl.value) / portfolio_value.value
        daily_loss_limit_ratio = risk_limits.daily_loss_limit.value / portfolio_value.value

        if loss_ratio > daily_loss_limit_ratio:
            # Trigger circuit breaker
            circuit_breaker_event = CircuitBreakerTriggered(
                breaker_type="daily_loss",
                trigger_reason=f"Daily loss {loss_ratio:.2%} exceeds limit {daily_loss_limit_ratio:.2%}",
                portfolio_id=str(portfolio_id),
                duration_minutes=60  # 1 hour circuit breaker
            )
            await self._event_bus.publish(circuit_breaker_event)
            return True

        return False

    async def _get_risk_limits(self, portfolio_id: UUID) -> Optional[RiskLimits]:
        """Get risk limits for portfolio."""
        # This would typically use a specialized query
        all_limits = await self._risk_limits_repository.find_all()
        for limits in all_limits:
            if limits.portfolio_id == portfolio_id:
                return limits
        return None

    async def _get_portfolio_values(self, portfolio_id: UUID, days: int) -> List[Money]:
        """Get historical portfolio values."""
        # This would typically query historical portfolio values
        # For now, return empty list
        return []