"""
Risk Limits Entity - DDD Implementation
Clean domain model following SOLID principles
"""

from dataclasses import dataclass, field
from typing import Optional, Dict
from uuid import UUID, uuid4
from datetime import datetime
from decimal import Decimal

from src.domain.value_objects import Money


@dataclass
class RiskLimits:
    """
    Risk limits entity following DDD principles.
    Encapsulates risk limits business logic and state.
    """
    portfolio_id: UUID
    max_position_size: Decimal  # As percentage (0.1 = 10%)
    max_portfolio_exposure: Decimal  # As percentage (0.8 = 80%)
    daily_loss_limit: Money  # Absolute amount
    var_limit: Money  # Value at Risk limit
    max_drawdown_limit: Decimal  # As percentage (0.15 = 15%)
    max_leverage: Decimal = Decimal('1.0')  # Maximum leverage allowed
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_updated: datetime = field(default_factory=datetime.utcnow)

    def update_position_size_limit(self, new_limit: Decimal) -> None:
        """
        Update maximum position size limit.
        Business logic encapsulated in the entity.
        """
        if not Decimal('0') < new_limit <= Decimal('1'):
            raise ValueError("Position size limit must be between 0 and 1")

        self.max_position_size = new_limit
        self.last_updated = datetime.utcnow()

    def update_portfolio_exposure_limit(self, new_limit: Decimal) -> None:
        """
        Update maximum portfolio exposure limit.
        Business logic encapsulated in the entity.
        """
        if not Decimal('0') < new_limit <= Decimal('1'):
            raise ValueError("Portfolio exposure limit must be between 0 and 1")

        self.max_portfolio_exposure = new_limit
        self.last_updated = datetime.utcnow()

    def update_daily_loss_limit(self, new_limit: Money) -> None:
        """
        Update daily loss limit.
        Business logic encapsulated in the entity.
        """
        if new_limit.value <= 0:
            raise ValueError("Daily loss limit must be positive")

        self.daily_loss_limit = new_limit
        self.last_updated = datetime.utcnow()

    def update_var_limit(self, new_limit: Money) -> None:
        """
        Update VaR limit.
        Business logic encapsulated in the entity.
        """
        if new_limit.value <= 0:
            raise ValueError("VaR limit must be positive")

        self.var_limit = new_limit
        self.last_updated = datetime.utcnow()

    def update_drawdown_limit(self, new_limit: Decimal) -> None:
        """
        Update maximum drawdown limit.
        Business logic encapsulated in the entity.
        """
        if not Decimal('0') < new_limit <= Decimal('1'):
            raise ValueError("Drawdown limit must be between 0 and 1")

        self.max_drawdown_limit = new_limit
        self.last_updated = datetime.utcnow()

    def update_leverage_limit(self, new_limit: Decimal) -> None:
        """
        Update maximum leverage limit.
        Business logic encapsulated in the entity.
        """
        if new_limit <= Decimal('0'):
            raise ValueError("Leverage limit must be positive")

        self.max_leverage = new_limit
        self.last_updated = datetime.utcnow()

    def calculate_max_position_value(self, portfolio_value: Money) -> Money:
        """
        Calculate maximum position value based on portfolio value.
        Business logic encapsulated in the entity.
        """
        max_value = portfolio_value.value * self.max_position_size
        return Money(max_value)

    def calculate_max_portfolio_exposure(self, portfolio_value: Money) -> Money:
        """
        Calculate maximum portfolio exposure based on portfolio value.
        Business logic encapsulated in the entity.
        """
        max_exposure = portfolio_value.value * self.max_portfolio_exposure
        return Money(max_exposure)

    def calculate_max_drawdown_amount(self, portfolio_value: Money) -> Money:
        """
        Calculate maximum drawdown amount based on portfolio value.
        Business logic encapsulated in the entity.
        """
        max_drawdown_amount = portfolio_value.value * self.max_drawdown_limit
        return Money(max_drawdown_amount)

    def validate_position_size(self, position_value: Money, portfolio_value: Money) -> tuple[bool, str]:
        """
        Validate if position size is within limits.
        Returns (is_valid, error_message).
        Business logic encapsulated in the entity.
        """
        max_position_value = self.calculate_max_position_value(portfolio_value)
        if position_value.value > max_position_value.value:
            return False, f"Position value {position_value.value} exceeds limit {max_position_value.value}"
        return True, ""

    def validate_portfolio_exposure(self, total_exposure: Money, portfolio_value: Money) -> tuple[bool, str]:
        """
        Validate if portfolio exposure is within limits.
        Returns (is_valid, error_message).
        Business logic encapsulated in the entity.
        """
        max_exposure = self.calculate_max_portfolio_exposure(portfolio_value)
        if total_exposure.value > max_exposure.value:
            return False, f"Portfolio exposure {total_exposure.value} exceeds limit {max_exposure.value}"
        return True, ""

    def validate_daily_loss(self, daily_pnl: Money) -> tuple[bool, str]:
        """
        Validate if daily loss is within limits.
        Returns (is_valid, error_message).
        Business logic encapsulated in the entity.
        """
        if daily_pnl.value >= 0:  # Profit or break-even
            return True, ""
        
        if abs(daily_pnl.value) > self.daily_loss_limit.value:
            return False, f"Daily loss {abs(daily_pnl.value)} exceeds limit {self.daily_loss_limit.value}"
        return True, ""

    def validate_var(self, current_var: Money) -> tuple[bool, str]:
        """
        Validate if current VaR is within limits.
        Returns (is_valid, error_message).
        Business logic encapsulated in the entity.
        """
        if current_var.value > self.var_limit.value:
            return False, f"Current VaR {current_var.value} exceeds limit {self.var_limit.value}"
        return True, ""

    def validate_drawdown(self, current_drawdown: Money, portfolio_value: Money) -> tuple[bool, str]:
        """
        Validate if current drawdown is within limits.
        Returns (is_valid, error_message).
        Business logic encapsulated in the entity.
        """
        max_drawdown_amount = self.calculate_max_drawdown_amount(portfolio_value)
        if current_drawdown.value > max_drawdown_amount.value:
            return False, f"Current drawdown {current_drawdown.value} exceeds limit {max_drawdown_amount.value}"
        return True, ""

    def validate_leverage(self, current_leverage: Decimal) -> tuple[bool, str]:
        """
        Validate if current leverage is within limits.
        Returns (is_valid, error_message).
        Business logic encapsulated in the entity.
        """
        if current_leverage > self.max_leverage:
            return False, f"Current leverage {current_leverage} exceeds limit {self.max_leverage}"
        return True, ""

    def validate(self) -> list[str]:
        """
        Validate risk limits business rules.
        Returns list of validation errors.
        Business logic encapsulated in the entity.
        """
        errors = []

        if not Decimal('0') < self.max_position_size <= Decimal('1'):
            errors.append("Max position size must be between 0 and 1")

        if not Decimal('0') < self.max_portfolio_exposure <= Decimal('1'):
            errors.append("Max portfolio exposure must be between 0 and 1")

        if self.daily_loss_limit.value <= 0:
            errors.append("Daily loss limit must be positive")

        if self.var_limit.value <= 0:
            errors.append("VaR limit must be positive")

        if not Decimal('0') < self.max_drawdown_limit <= Decimal('1'):
            errors.append("Max drawdown limit must be between 0 and 1")

        if self.max_leverage <= Decimal('0'):
            errors.append("Max leverage must be positive")

        return errors

    def get_summary(self) -> Dict[str, any]:
        """
        Get risk limits summary.
        Business logic encapsulated in the entity.
        """
        return {
            'id': str(self.id),
            'portfolio_id': str(self.portfolio_id),
            'max_position_size': float(self.max_position_size),
            'max_portfolio_exposure': float(self.max_portfolio_exposure),
            'daily_loss_limit': float(self.daily_loss_limit.value),
            'var_limit': float(self.var_limit.value),
            'max_drawdown_limit': float(self.max_drawdown_limit),
            'max_leverage': float(self.max_leverage),
            'created_at': self.created_at.isoformat(),
            'last_updated': self.last_updated.isoformat()
        }