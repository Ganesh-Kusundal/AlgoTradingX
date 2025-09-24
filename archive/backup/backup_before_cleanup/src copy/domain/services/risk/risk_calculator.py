#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pure Risk Calculator Domain Service

This module contains ONLY pure business logic for risk calculations.
NO external dependencies, I/O operations, or infrastructure concerns.

EXTRACTED FROM:
- src/core/portfolio_separated.py (RiskCalculator class)
- src/core/production_portfolio.py (RiskManager class)

PURE BUSINESS RULES:
- Risk metric calculations
- Business rule validation for risk limits
- Portfolio risk assessment
- Value at Risk calculations
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
from decimal import Decimal
from enum import Enum
import math

from src.domain.value_objects.portfolio.money import Money
from src.domain.value_objects.portfolio.price import Price
from src.domain.entities.portfolio.portfolio import Portfolio, Position


class RiskLimitType(str, Enum):
    """Risk limit types for business validation."""
    DAILY_LOSS_ABSOLUTE = "daily_loss_absolute"
    DAILY_LOSS_PERCENTAGE = "daily_loss_percentage"
    POSITION_SIZE = "position_size"
    GROSS_EXPOSURE = "gross_exposure"
    NET_EXPOSURE = "net_exposure"
    LEVERAGE = "leverage"
    CONCENTRATION = "concentration"


@dataclass(frozen=True)
class RiskMetrics:
    """Pure risk metrics value object."""
    var_daily: Money
    sharpe_ratio: Decimal
    max_drawdown: Money
    leverage: Decimal
    concentration: Decimal
    total_positions: int
    
    def is_within_limits(self, max_leverage: Decimal = Decimal('3.0'), 
                        max_concentration: Decimal = Decimal('0.25')) -> bool:
        """Check if risk metrics are within limits - pure business rule."""
        return (self.leverage <= max_leverage and 
                self.concentration <= max_concentration)


@dataclass(frozen=True)
class RiskLimits:
    """Risk limits configuration for business validation."""
    max_daily_loss_absolute: Money
    max_daily_loss_percentage: Decimal
    max_position_size_percentage: Decimal
    max_leverage: Decimal
    max_concentration: Decimal
    
    @classmethod
    def default_limits(cls, currency: str = "USD") -> 'RiskLimits':
        """Create default risk limits - pure business configuration."""
        return cls(
            max_daily_loss_absolute=Money(value=Decimal('50000'), currency=currency),
            max_daily_loss_percentage=Decimal('0.05'),  # 5%
            max_position_size_percentage=Decimal('0.25'),  # 25%
            max_leverage=Decimal('2.0'),
            max_concentration=Decimal('0.30')  # 30%
        )


class RiskCalculator:
    """
    Pure Risk Calculator Domain Service
    
    Contains ONLY business logic for risk calculations.
    NO I/O, database access, logging, or infrastructure concerns.
    """
    
    def __init__(self):
        """Initialize risk calculator with empty state."""
        self._historical_returns: List[Decimal] = []
    
    def calculate_portfolio_var(self, portfolio: Portfolio, 
                              market_prices: Dict[str, Price],
                              confidence_level: Decimal = Decimal('0.05')) -> Money:
        """Calculate Value at Risk for portfolio - pure business calculation."""
        if not portfolio.positions or len(self._historical_returns) < 30:
            return Money.zero(portfolio.cash_balance.currency)
        
        # Calculate historical volatility from returns
        returns = self._historical_returns[-30:]  # Last 30 periods
        mean_return = sum(returns) / len(returns)
        variance = sum((r - mean_return) ** 2 for r in returns) / len(returns)
        volatility = variance ** Decimal('0.5')
        
        # Calculate portfolio value
        portfolio_value = portfolio.get_total_value(market_prices)
        
        # VaR calculation using normal distribution approximation
        z_score = self._get_z_score(confidence_level)
        var_amount = portfolio_value.value * volatility * z_score
        
        return Money(value=abs(var_amount), currency=portfolio_value.currency)
    
    def calculate_portfolio_leverage(self, portfolio: Portfolio, 
                                   market_prices: Dict[str, Price]) -> Decimal:
        """Calculate portfolio leverage - pure business calculation."""
        total_position_value = Decimal('0')
        
        for symbol_str, position in portfolio.positions.items():
            if position.side.value != "FLAT":
                market_price = market_prices.get(symbol_str, position.market_price)
                position_value = Decimal(str(position.quantity.value)) * market_price.value
                total_position_value += position_value
        
        portfolio_value = portfolio.get_total_value(market_prices)
        
        if portfolio_value.value <= 0:
            return Decimal('0')
        
        return total_position_value / portfolio_value.value
    
    def calculate_concentration_risk(self, portfolio: Portfolio, 
                                   market_prices: Dict[str, Price]) -> Decimal:
        """Calculate concentration risk (largest position %) - pure business calculation."""
        if not portfolio.positions:
            return Decimal('0')
        
        position_values = []
        for symbol_str, position in portfolio.positions.items():
            if position.side.value != "FLAT":
                market_price = market_prices.get(symbol_str, position.market_price)
                position_value = Decimal(str(position.quantity.value)) * market_price.value
                position_values.append(position_value)
        
        if not position_values:
            return Decimal('0')
        
        total_value = sum(position_values)
        max_position = max(position_values)
        
        return max_position / total_value if total_value > 0 else Decimal('0')
    
    def calculate_sharpe_ratio(self, risk_free_rate: Decimal = Decimal('0.05')) -> Decimal:
        """Calculate Sharpe ratio - pure business calculation."""
        if len(self._historical_returns) < 30:
            return Decimal('0')
        
        returns = self._historical_returns[-30:]
        mean_return = sum(returns) / len(returns) * 252  # Annualized
        
        # Calculate volatility
        mean_for_vol = sum(returns) / len(returns)
        variance = sum((r - mean_for_vol) ** 2 for r in returns) / len(returns)
        volatility = variance ** Decimal('0.5') * (Decimal('252') ** Decimal('0.5'))
        
        if volatility == 0:
            return Decimal('0')
        
        return (mean_return - risk_free_rate) / volatility
    
    def calculate_max_drawdown(self, equity_curve: List[Money]) -> Money:
        """Calculate maximum drawdown - pure business calculation."""
        if len(equity_curve) < 2:
            return Money.zero(equity_curve[0].currency if equity_curve else "USD")
        
        peak = equity_curve[0]
        max_dd = Money.zero(equity_curve[0].currency)
        
        for current_value in equity_curve[1:]:
            if current_value.value > peak.value:
                peak = current_value
            
            drawdown_amount = peak.value - current_value.value
            if drawdown_amount > max_dd.value:
                max_dd = Money(value=drawdown_amount, currency=peak.currency)
        
        return max_dd
    
    def calculate_risk_metrics(self, portfolio: Portfolio, 
                             market_prices: Dict[str, Price],
                             equity_curve: Optional[List[Money]] = None) -> RiskMetrics:
        """Calculate comprehensive risk metrics - pure business calculation."""
        return RiskMetrics(
            var_daily=self.calculate_portfolio_var(portfolio, market_prices),
            sharpe_ratio=self.calculate_sharpe_ratio(),
            max_drawdown=self.calculate_max_drawdown(equity_curve or [portfolio.get_total_value(market_prices)]),
            leverage=self.calculate_portfolio_leverage(portfolio, market_prices),
            concentration=self.calculate_concentration_risk(portfolio, market_prices),
            total_positions=len([p for p in portfolio.positions.values() if p.side.value != "FLAT"])
        )
    
    def validate_risk_limits(self, portfolio: Portfolio, 
                           market_prices: Dict[str, Price],
                           limits: RiskLimits,
                           daily_pnl: Money) -> List[str]:
        """Validate portfolio against risk limits - pure business rule validation."""
        violations = []
        
        # Check daily loss absolute
        if daily_pnl.value < -limits.max_daily_loss_absolute.value:
            violations.append(f"Daily loss {daily_pnl.value} exceeds absolute limit {limits.max_daily_loss_absolute.value}")
        
        # Check daily loss percentage
        portfolio_value = portfolio.get_total_value(market_prices)
        if portfolio_value.value > 0:
            daily_loss_pct = abs(daily_pnl.value) / portfolio_value.value
            if daily_loss_pct > limits.max_daily_loss_percentage:
                violations.append(f"Daily loss percentage {daily_loss_pct} exceeds limit {limits.max_daily_loss_percentage}")
        
        # Check leverage
        leverage = self.calculate_portfolio_leverage(portfolio, market_prices)
        if leverage > limits.max_leverage:
            violations.append(f"Leverage {leverage} exceeds limit {limits.max_leverage}")
        
        # Check concentration
        concentration = self.calculate_concentration_risk(portfolio, market_prices)
        if concentration > limits.max_concentration:
            violations.append(f"Concentration {concentration} exceeds limit {limits.max_concentration}")
        
        return violations
    
    def can_place_order(self, portfolio: Portfolio, 
                       order_value: Money,
                       limits: RiskLimits,
                       market_prices: Dict[str, Price]) -> bool:
        """Check if order can be placed within risk limits - pure business rule."""
        portfolio_value = portfolio.get_total_value(market_prices)
        
        # Check position size limit
        position_size_pct = order_value.value / portfolio_value.value if portfolio_value.value > 0 else Decimal('1')
        if position_size_pct > limits.max_position_size_percentage:
            return False
        
        # Check if order would exceed leverage limit (simplified)
        current_leverage = self.calculate_portfolio_leverage(portfolio, market_prices)
        estimated_new_leverage = current_leverage + (order_value.value / portfolio_value.value)
        if estimated_new_leverage > limits.max_leverage:
            return False
        
        return True
    
    def update_returns(self, portfolio_return: Decimal) -> None:
        """Update historical returns for risk calculations - pure business logic."""
        self._historical_returns.append(portfolio_return)
        # Keep last 252 trading days (1 year)
        if len(self._historical_returns) > 252:
            self._historical_returns.pop(0)
    
    def _get_z_score(self, confidence_level: Decimal) -> Decimal:
        """Get Z-score for confidence level - pure mathematical calculation."""
        # Simplified approximation for common confidence levels
        if confidence_level <= Decimal('0.01'):
            return Decimal('2.33')
        elif confidence_level <= Decimal('0.05'):
            return Decimal('1.645')
        elif confidence_level <= Decimal('0.10'):
            return Decimal('1.28')
        else:
            return Decimal('1.0')


# Pure business rule validation functions

def validate_order_risk(portfolio: Portfolio, 
                       order_value: Money,
                       symbol: str,
                       limits: RiskLimits,
                       market_prices: Dict[str, Price]) -> List[str]:
    """Validate order against risk rules - pure business validation."""
    violations = []
    
    portfolio_value = portfolio.get_total_value(market_prices)
    
    # Position size validation
    position_size_pct = order_value.value / portfolio_value.value if portfolio_value.value > 0 else Decimal('1')
    if position_size_pct > limits.max_position_size_percentage:
        violations.append(f"Order size {position_size_pct} exceeds position limit {limits.max_position_size_percentage}")
    
    # Concentration validation (if adding to existing position)
    existing_position = portfolio.get_position(symbol)
    if existing_position and existing_position.side.value != "FLAT":
        current_position_value = existing_position.market_value()
        new_position_value = current_position_value.value + order_value.value
        concentration = new_position_value / portfolio_value.value if portfolio_value.value > 0 else Decimal('1')
        
        if concentration > limits.max_concentration:
            violations.append(f"Position concentration {concentration} would exceed limit {limits.max_concentration}")
    
    return violations


def calculate_position_risk_contribution(position: Position, 
                                       portfolio_value: Money,
                                       volatility: Decimal) -> Decimal:
    """Calculate position's contribution to portfolio risk - pure business calculation."""
    position_weight = position.market_value().value / portfolio_value.value if portfolio_value.value > 0 else Decimal('0')
    return position_weight * volatility


def is_portfolio_within_risk_tolerance(risk_metrics: RiskMetrics, 
                                     limits: RiskLimits) -> bool:
    """Check if portfolio is within risk tolerance - pure business rule."""
    return (risk_metrics.leverage <= limits.max_leverage and
            risk_metrics.concentration <= limits.max_concentration)