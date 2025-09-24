
"""
Risk Profile Entity - DDD Implementation
Clean domain model following SOLID principles
"""

from dataclasses import dataclass, field
from typing import Optional, Dict
from uuid import UUID, uuid4
from datetime import datetime
from enum import Enum
from decimal import Decimal

from src.domain.value_objects import Money


class RiskTolerance(Enum):
    """Risk tolerance levels."""
    CONSERVATIVE = 'CONSERVATIVE'
    MODERATE = 'MODERATE'
    AGGRESSIVE = 'AGGRESSIVE'


@dataclass
class RiskProfile:
    """
    Risk profile entity following DDD principles.
    Encapsulates risk profile business logic and state.
    """
    portfolio_id: UUID
    risk_tolerance: RiskTolerance
    max_position_size_percentage: Decimal = Decimal('0.1')  # 10% default
    max_portfolio_exposure_percentage: Decimal = Decimal('0.8')  # 80% default
    daily_loss_limit_percentage: Decimal = Decimal('0.05')  # 5% default
    var_confidence_level: Decimal = Decimal('0.95')  # 95% default
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_updated: datetime = field(default_factory=datetime.utcnow)

    def update_risk_tolerance(self, new_tolerance: RiskTolerance) -> None:
        """
        Update risk tolerance and adjust limits accordingly.
        Business logic encapsulated in the entity.
        """
        self.risk_tolerance = new_tolerance
        
        # Adjust limits based on risk tolerance
        if new_tolerance == RiskTolerance.CONSERVATIVE:
            self.max_position_size_percentage = Decimal('0.05')  # 5%
            self.max_portfolio_exposure_percentage = Decimal('0.6')  # 60%
            self.daily_loss_limit_percentage = Decimal('0.02')  # 2%
        elif new_tolerance == RiskTolerance.MODERATE:
            self.max_position_size_percentage = Decimal('0.1')  # 10%
            self.max_portfolio_exposure_percentage = Decimal('0.8')  # 80%
            self.daily_loss_limit_percentage = Decimal('0.05')  # 5%
        elif new_tolerance == RiskTolerance.AGGRESSIVE:
            self.max_position_size_percentage = Decimal('0.2')  # 20%
            self.max_portfolio_exposure_percentage = Decimal('0.95')  # 95%
            self.daily_loss_limit_percentage = Decimal('0.1')  # 10%

        self.last_updated = datetime.utcnow()

    def update_position_size_limit(self, new_limit: Decimal) -> None:
        """
        Update maximum position size limit.
        Business logic encapsulated in the entity.
        """
        if not Decimal('0') < new_limit <= Decimal('1'):
            raise ValueError("Position size limit must be between 0 and 1")

        self.max_position_size_percentage = new_limit
        self.last_updated = datetime.utcnow()

    def update_portfolio_exposure_limit(self, new_limit: Decimal) -> None:
        """
        Update maximum portfolio exposure limit.
        Business logic encapsulated in the entity.
        """
        if not Decimal('0') < new_limit <= Decimal('1'):
            raise ValueError("Portfolio exposure limit must be between 0 and 1")

        self.max_portfolio_exposure_percentage = new_limit
        self.last_updated = datetime.utcnow()

    def update_daily_loss_limit(self, new_limit: Decimal) -> None:
        """
        Update daily loss limit.
        Business logic encapsulated in the entity.
        """
        if not Decimal('0') < new_limit <= Decimal('1'):
            raise ValueError("Daily loss limit must be between 0 and 1")

        self.daily_loss_limit_percentage = new_limit
        self.last_updated = datetime.utcnow()

    def calculate_max_position_value(self, portfolio_value: Money) -> Money:
        """
        Calculate maximum position value based on portfolio value.
        Business logic encapsulated in the entity.
        """
        max_value = portfolio_value.value * self.max_position_size_percentage
        return Money(value=max_value)

    def calculate_max_portfolio_exposure(self, portfolio_value: Money) -> Money:
        """
        Calculate maximum portfolio exposure based on portfolio value.
        Business logic encapsulated in the entity.
        """
        max_exposure = portfolio_value.value * self.max_portfolio_exposure_percentage
        return Money(value=max_exposure)

    def calculate_daily_loss_limit(self, portfolio_value: Money) -> Money:
        """
        Calculate daily loss limit based on portfolio value.
        Business logic encapsulated in the entity.
        """
        loss_limit = portfolio_value.value * self.daily_loss_limit_percentage
        return Money(value=loss_limit)

    def validate_position_size(self, position_value: Money, portfolio_value: Money) -> bool:
        """
        Validate if position size is within limits.
        Business logic encapsulated in the entity.
        """
        max_position_value = self.calculate_max_position_value(portfolio_value)
        return position_value.value <= max_position_value.value

    def validate_portfolio_exposure(self, total_exposure: Money, portfolio_value: Money) -> bool:
        """
        Validate if portfolio exposure is within limits.
        Business logic encapsulated in the entity.
        """
        max_exposure = self.calculate_max_portfolio_exposure(portfolio_value)
        return total_exposure.value <= max_exposure.value

    def validate_daily_loss(self, daily_pnl: Money, portfolio_value: Money) -> bool:
        """
        Validate if daily loss is within limits.
        Business logic encapsulated in the entity.
        """
        if daily_pnl.value >= Decimal('0'):  # Profit or break-even
            return True
        
        loss_limit = self.calculate_daily_loss_limit(portfolio_value)
        return abs(daily_pnl.value) <= loss_limit.value

    def validate(self) -> list[str]:
        """
        Validate risk profile business rules.
        Returns list of validation errors.
        """
        errors = []

        if not Decimal('0') < self.max_position_size_percentage <= Decimal('1'):
            errors.append("Max position size percentage must be between 0 and 1")

        if not Decimal('0') < self.max_portfolio_exposure_percentage <= Decimal('1'):
            errors.append("Max portfolio exposure percentage must be between 0 and 1")

        if not Decimal('0') < self.daily_loss_limit_percentage <= Decimal('1'):
            errors.append("Daily loss limit percentage must be between 0 and 1")

        if not Decimal('0') < self.var_confidence_level <= Decimal('1'):
            errors.append("VaR confidence level must be between 0 and 1")

        return errors

    def get_summary(self) -> Dict[str, Decimal]:
        """
        Get risk profile summary.
        Business logic encapsulated in the entity.
        """
        return {
            'id': str(self.id),
            'portfolio_id': str(self.portfolio_id),
            'risk_tolerance': self.risk_tolerance.value,
            'max_position_size_percentage': self.max_position_size_percentage,
            'max_portfolio_exposure_percentage': self.max_portfolio_exposure_percentage,
            'daily_loss_limit_percentage': self.daily_loss_limit_percentage,
            'var_confidence_level': self.var_confidence_level,
            'created_at': self.created_at.isoformat(),
            'last_updated': self.last_updated.isoformat()
        }
