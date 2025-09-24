#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Enhanced risk management with kill switches and daily risk caps.
"""

import logging
from typing import Dict, Any, List
from datetime import datetime, time
from dataclasses import dataclass
from enum import Enum

# Domain imports
from src.domain.value_objects import Money
from src.domain.entities.trading.order import Order, OrderType, OrderStatus, Side

# Use standard Python logging (domain layer should not depend on infrastructure)
import logging

logger = logging.getLogger(__name__)


class RiskLimitType(Enum):
    """Types of risk limits."""
    DAILY_LOSS = "daily_loss"
    POSITION_SIZE = "position_size"
    LEVERAGE = "leverage"
    CONCENTRATION = "concentration"


@dataclass
class RiskLimit:
    """Risk limit configuration."""
    limit_type: RiskLimitType
    value: float
    enabled: bool = True


class KillSwitch:
    """Kill switch for emergency stopping."""
    
    def __init__(self):
        self._triggered = False
        self._reason = None
        
    def trigger(self, reason: str):
        """Trigger the kill switch."""
        self._triggered = True
        self._reason = reason
        logger.error("Kill switch triggered", reason=reason)
        metrics.record_counter("kill_switch_triggered", 1, reason=reason)
        
    def is_active(self) -> bool:
        """Check if kill switch is active."""
        return self._triggered
        
    def get_reason(self) -> str:
        """Get reason for kill switch activation."""
        return self._reason


class RetryPolicy:
    """Retry policy with exponential backoff."""
    
    def __init__(self, max_attempts: int = 3, base_delay: float = 1.0, max_delay: float = 60.0):
        self.max_attempts = max_attempts
        self.base_delay = base_delay
        self.max_delay = max_delay
        
    def get_delay(self, attempt: int) -> float:
        """Calculate delay for attempt."""
        import random
        delay = min(self.base_delay * (2 ** (attempt - 1)), self.max_delay)
        # Add jitter
        jitter = random.uniform(0, delay * 0.1)
        return delay + jitter


class RiskManager:
    """Enhanced risk manager with comprehensive controls."""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize risk manager.
        
        Args:
            config: Risk configuration
        """
        self.config = config
        self.kill_switch = KillSwitch()
        self.limits = self._parse_limits(config.get('limits', {}))
        self.daily_pnl = 0.0
        self.daily_orders = 0
        self.positions = {}
        self.last_reset_date = datetime.now().date()
        
        # Trading hours
        self.market_open = time(9, 15)  # 9:15 AM
        self.market_close = time(15, 30)  # 3:30 PM
        
    def _parse_limits(self, limits_config: Dict[str, Any]) -> Dict[RiskLimitType, RiskLimit]:
        """Parse risk limits from configuration."""
        limits = {}
        
        # Daily loss limit
        daily_loss_config = limits_config.get('daily_loss', {})
        limits[RiskLimitType.DAILY_LOSS] = RiskLimit(
            limit_type=RiskLimitType.DAILY_LOSS,
            value=daily_loss_config.get('max_loss', 50000.0),  # 50k INR
            enabled=daily_loss_config.get('enabled', True)
        )
        
        # Position size limit
        position_config = limits_config.get('position_size', {})
        limits[RiskLimitType.POSITION_SIZE] = RiskLimit(
            limit_type=RiskLimitType.POSITION_SIZE,
            value=position_config.get('max_percentage', 0.25),  # 25% of portfolio
            enabled=position_config.get('enabled', True)
        )
        
        # Leverage limit
        leverage_config = limits_config.get('leverage', {})
        limits[RiskLimitType.LEVERAGE] = RiskLimit(
            limit_type=RiskLimitType.LEVERAGE,
            value=leverage_config.get('max_leverage', 2.0),
            enabled=leverage_config.get('enabled', True)
        )
        
        return limits
        
    def check_order_risk(self, order: Order, portfolio_value: float) -> bool:
        """
        Check if order complies with risk limits.
        
        Args:
            order: Order to check
            portfolio_value: Current portfolio value
            
        Returns:
            True if order is allowed, False otherwise
        """
        # Check if kill switch is active
        if self.kill_switch.is_active():
            logger.warning("Order rejected due to active kill switch", 
                          order_id=order.order_id, 
                          reason=self.kill_switch.get_reason())
            return False
            
        # Check trading hours
        if not self._is_market_hours():
            logger.warning("Order rejected due to outside trading hours", 
                          order_id=order.order_id)
            return False
            
        # Check daily order limit
        daily_order_limit = self.config.get('daily_order_limit', 1000)
        if self.daily_orders >= daily_order_limit:
            logger.error("Daily order limit exceeded", 
                        daily_orders=self.daily_orders, 
                        limit=daily_order_limit)
            self.kill_switch.trigger("Daily order limit exceeded")
            return False
            
        # Check position size limit
        position_limit = self.limits.get(RiskLimitType.POSITION_SIZE)
        if position_limit and position_limit.enabled:
            position_value = float(order.quantity.amount) * self._get_current_price(order.symbol)
            position_percentage = position_value / portfolio_value
            if position_percentage > position_limit.value:
                logger.warning("Order rejected due to position size limit", 
                              order_id=order.order_id,
                              position_percentage=position_percentage,
                              limit=position_limit.value)
                return False
                
        # Check concentration limit (simplified)
        concentration_limit = self.config.get('concentration_limit', 0.4)  # 40%
        symbol_exposure = self._get_symbol_exposure(order.symbol) + float(order.quantity.amount)
        concentration = symbol_exposure / portfolio_value
        if concentration > concentration_limit:
            logger.warning("Order rejected due to concentration limit", 
                          order_id=order.order_id,
                          concentration=concentration,
                          limit=concentration_limit)
            return False
            
        # Increment daily order counter
        self.daily_orders += 1
        metrics.record_counter("orders_submitted", 1)
        
        return True
        
    def check_portfolio_risk(self, portfolio_value: float, positions: Dict[str, Any]) -> bool:
        """
        Check overall portfolio risk.
        
        Args:
            portfolio_value: Current portfolio value
            positions: Current positions
            
        Returns:
            True if portfolio is within risk limits, False otherwise
        """
        # Check daily loss limit
        daily_loss_limit = self.limits.get(RiskLimitType.DAILY_LOSS)
        if daily_loss_limit and daily_loss_limit.enabled:
            if self.daily_pnl <= -daily_loss_limit.value:
                logger.error("Daily loss limit exceeded", 
                            daily_pnl=self.daily_pnl, 
                            limit=daily_loss_limit.value)
                self.kill_switch.trigger("Daily loss limit exceeded")
                return False
                
        # Check leverage limit
        leverage_limit = self.limits.get(RiskLimitType.LEVERAGE)
        if leverage_limit and leverage_limit.enabled:
            total_exposure = sum(
                abs(float(pos['quantity']) * self._get_current_price(symbol))
                for symbol, pos in positions.items()
            )
            leverage = total_exposure / portfolio_value if portfolio_value > 0 else 0
            if leverage > leverage_limit.value:
                logger.error("Leverage limit exceeded", 
                            leverage=leverage, 
                            limit=leverage_limit.value)
                self.kill_switch.trigger("Leverage limit exceeded")
                return False
                
        return True
        
    def update_pnl(self, pnl: float):
        """
        Update daily PnL.
        
        Args:
            pnl: Profit/Loss to add
        """
        self._reset_daily_if_needed()
        self.daily_pnl += pnl
        metrics.record_gauge("daily_pnl", self.daily_pnl)
        
    def record_fill(self, order: Order, fill_price: float, fill_quantity: float, commission: float):
        """
        Record order fill for risk management.
        
        Args:
            order: Filled order
            fill_price: Fill price
            fill_quantity: Fill quantity
            commission: Commission paid
        """
        # Update positions
        symbol = str(order.symbol)
        if symbol not in self.positions:
            self.positions[symbol] = 0.0
            
        if order.side == Side.BUY:
            self.positions[symbol] += fill_quantity
        else:
            self.positions[symbol] -= fill_quantity
            
        # Update PnL
        notional = fill_price * fill_quantity
        cost = commission
        if order.side == Side.BUY:
            pnl = -notional - cost
        else:
            pnl = notional - cost
            
        self.update_pnl(pnl)
        
        logger.info("Fill recorded", 
                   order_id=order.order_id,
                   symbol=symbol,
                   fill_price=fill_price,
                   fill_quantity=fill_quantity,
                   pnl=pnl)
        
    def _get_current_price(self, symbol) -> float:
        """Get current price for symbol (simplified)."""
        # In a real system, this would query market data
        return 100.0  # Placeholder
        
    def _get_symbol_exposure(self, symbol) -> float:
        """Get current exposure to symbol."""
        return abs(self.positions.get(str(symbol), 0.0)) * self._get_current_price(symbol)
        
    def _is_market_hours(self) -> bool:
        """Check if current time is within market hours."""
        now = datetime.now().time()
        return self.market_open <= now <= self.market_close
        
    def _reset_daily_if_needed(self):
        """Reset daily counters if needed."""
        today = datetime.now().date()
        if today != self.last_reset_date:
            self.daily_pnl = 0.0
            self.daily_orders = 0
            self.last_reset_date = today
            logger.info("Daily counters reset")
            
    def get_risk_report(self) -> Dict[str, Any]:
        """Get current risk report."""
        return {
            "daily_pnl": self.daily_pnl,
            "daily_orders": self.daily_orders,
            "kill_switch_active": self.kill_switch.is_active(),
            "kill_switch_reason": self.kill_switch.get_reason() if self.kill_switch.is_active() else None,
            "positions": self.positions,
            "limits": {
                limit_type.value: {
                    "value": limit.value,
                    "enabled": limit.enabled
                }
                for limit_type, limit in self.limits.items()
            }
        }


class IdempotentOrderManager:
    """Order manager that ensures idempotent order handling."""
    
    def __init__(self):
        self._processed_orders = set()
        self._order_attempts = {}
        
    def is_order_processed(self, order_id: str) -> bool:
        """Check if order has already been processed."""
        return order_id in self._processed_orders
        
    def mark_order_processed(self, order_id: str):
        """Mark order as processed."""
        self._processed_orders.add(order_id)
        
    def get_order_attempts(self, order_id: str) -> int:
        """Get number of attempts for order."""
        return self._order_attempts.get(order_id, 0)
        
    def increment_order_attempts(self, order_id: str):
        """Increment order attempts."""
        self._order_attempts[order_id] = self._order_attempts.get(order_id, 0) + 1
        
    def reset_order_tracking(self):
        """Reset order tracking (for testing)."""
        self._processed_orders.clear()
        self._order_attempts.clear()


# DEPRECATED: Global instances replaced with RegistryManager
# Registry functionality should be injected via dependency injection
# Domain layer should not directly import infrastructure

import warnings

# Registry will be injected via constructor or method parameters
_default_registry = None  # To be injected


def get_risk_manager(config: Dict[str, Any]) -> RiskManager:
    """DEPRECATED: Use RegistryManager instead."""
    warnings.warn(
        "Global risk manager is deprecated. Use RegistryManager with dependency injection.",
        DeprecationWarning,
        stacklevel=2
    )
    risk_manager = _default_registry.get_risk_manager()
    if risk_manager is None:
        risk_manager = RiskManager(config)
        _default_registry.register_risk_manager("default", risk_manager)
    return risk_manager


def get_order_manager() -> IdempotentOrderManager:
    """DEPRECATED: Use RegistryManager instead."""
    warnings.warn(
        "Global order manager is deprecated. Use RegistryManager with dependency injection.",
        DeprecationWarning,
        stacklevel=2
    )
    order_manager = _default_registry.get_order_manager()
    if order_manager is None:
        order_manager = IdempotentOrderManager()
        _default_registry.register_order_manager("default", order_manager)
    return order_manager