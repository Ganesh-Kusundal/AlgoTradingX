#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# risk_integration.py - Risk Manager Integration with Portfolio

"""
Risk Management Integration with Portfolio System

This module integrates the RiskManager with the Portfolio system to provide
production-grade risk controls for algorithmic trading.

Key Features:
- Integration with existing Portfolio class
- Kelly Criterion position sizing
- VaR-based risk limits
- Portfolio-level exposure controls
- Real-time risk monitoring

Usage:
    portfolio = RiskAwarePortfolio(data_handler, events, start_date, initial_capital, risk_config)
"""

from __future__ import annotations
import logging
from datetime import datetime
from typing import Dict, Any, Optional

from src.domain.entities.portfolio.portfolio import Portfolio
from src.domain.services.risk.risk.risk_manager import RiskManager, RiskConfig

logger = logging.getLogger(__name__)


class RiskAwarePortfolio(Portfolio):
    """
    Portfolio with integrated risk management.

    Extends the existing Portfolio class with risk management capabilities.
    """

    def __init__(self, data_handler, events, start_date: datetime,
                 initial_capital: float, risk_config: Optional[RiskConfig] = None, **kwargs):
        """
        Initialize risk-aware portfolio.

        Args:
            data_handler: Data handler for price information
            events: Event queue for orders
            start_date: Portfolio start date
            initial_capital: Initial capital
            risk_config: Risk management configuration
            **kwargs: Additional arguments for parent Portfolio
        """
        super().__init__(data_handler, events, start_date, initial_capital, **kwargs)

        # Initialize risk manager
        self.risk_manager = RiskManager(initial_capital, risk_config)

        # Track portfolio-level metrics for risk management
        self.total_exposure = 0.0
        self.risk_metrics = {
            'total_trades': 0,
            'winning_trades': 0,
            'losing_trades': 0,
            'largest_drawdown': 0.0,
            'current_drawdown': 0.0
        }

        logger.info("RiskAwarePortfolio initialized with risk management")

    def update_signal(self, signal: Any) -> None:
        """
        Process signal with risk management checks.

        Args:
            signal: SignalEvent from strategy
        """
        try:
            # Get current market data for position sizing
            symbol = signal.symbol
            current_price = self._get_current_price(symbol)
            stop_price = self._calculate_stop_price(symbol, current_price, signal.signal_type)

            if current_price is None or stop_price is None:
                logger.warning(f"Cannot determine price for {symbol}, skipping signal")
                return

            # Calculate position size with risk management
            position_size = self.risk_manager.compute_position(
                entry_price=current_price,
                stop_price=stop_price,
                total_exposure_dollars=self.total_exposure
            )

            if position_size == 0:
                logger.info(f"Risk management prevented trade for {symbol}")
                return

            # Create order with risk-managed position size
            order = self._create_risk_managed_order(
                symbol=symbol,
                signal_type=signal.signal_type,
                position_size=position_size,
                current_price=current_price
            )

            if order:
                self.events.put(order)
                logger.info(f"Risk-managed order created: {symbol} {order.side} {position_size} shares")

        except Exception as e:
            logger.error(f"Error processing signal with risk management: {e}")

    def update_fill(self, fill: Any) -> None:
        """
        Update portfolio with risk management tracking.

        Args:
            fill: FillEvent from execution
        """
        try:
            # Update base portfolio
            super().update_fill(fill)

            # Update risk metrics
            symbol = fill.symbol
            qty = fill.quantity if fill.direction.upper() == 'BUY' else -fill.quantity
            cost = float(fill.fill_cost)

            # Update exposure tracking
            if qty > 0:  # Buy
                self.total_exposure += cost
            else:  # Sell
                self.total_exposure -= cost

            # Update trade statistics
            self.risk_metrics['total_trades'] += 1

            # Calculate PnL for win/loss tracking
            if hasattr(fill, 'pnl') and fill.pnl:
                if fill.pnl > 0:
                    self.risk_metrics['winning_trades'] += 1
                else:
                    self.risk_metrics['losing_trades'] += 1

            logger.debug(f"Risk metrics updated for {symbol}: exposure={self.total_exposure}")

        except Exception as e:
            logger.error(f"Error updating fill with risk management: {e}")

    def _get_current_price(self, symbol: str) -> Optional[float]:
        """
        Get current market price for a symbol.

        Args:
            symbol: Trading symbol

        Returns:
            Current price or None if unavailable
        """
        try:
            # Try to get latest price from data handler
            if hasattr(self.data_handler, 'get_latest_bars_values'):
                prices = self.data_handler.get_latest_bars_values(symbol, 'close', N=1)
                if prices:
                    return prices[0]
            return None
        except Exception:
            return None

    def _calculate_stop_price(self, symbol: str, current_price: float, signal_type: str) -> Optional[float]:
        """
        Calculate stop price based on signal type and risk preferences.

        Args:
            symbol: Trading symbol
            current_price: Current market price
            signal_type: Signal type ('BUY' or 'SELL')

        Returns:
            Stop price or None if cannot calculate
        """
        try:
            # Simple stop calculation - 2% from entry
            # In production, this could use volatility-based stops
            risk_pct = 0.02  # 2% stop

            if signal_type == 'BUY':
                return current_price * (1 - risk_pct)
            else:  # SELL
                return current_price * (1 + risk_pct)

        except Exception:
            return None

    def _create_risk_managed_order(self, symbol: str, signal_type: str,
                                   position_size: int, current_price: float) -> Optional[Any]:
        """
        Create order with risk management constraints.

        Args:
            symbol: Trading symbol
            signal_type: Signal type
            position_size: Position size in shares
            current_price: Current market price

        Returns:
            OrderEvent or None if invalid
        """
        try:
            from src.domain.value_objects.execution.event import OrderEvent

            if position_size <= 0:
                return None

            # Determine order side
            side = 'BUY' if signal_type == 'LONG' else 'SELL'

            # Create order
            order = OrderEvent(
                symbol=symbol,
                order_type='MKT',  # Market order
                quantity=position_size,
                direction=side
            )

            logger.debug(f"Created risk-managed order: {symbol} {side} {position_size}")
            return order

        except Exception as e:
            logger.error(f"Error creating risk-managed order: {e}")
            return None

    def get_risk_metrics(self) -> Dict[str, Any]:
        """
        Get current risk metrics.

        Returns:
            Dict containing risk metrics
        """
        try:
            # Calculate win rate
            total_trades = self.risk_metrics['total_trades']
            win_rate = 0.0
            if total_trades > 0:
                win_rate = self.risk_metrics['winning_trades'] / total_trades

            return {
                **self.risk_manager.cfg.__dict__,
                'current_equity': self.current_holdings['total'],
                'total_exposure': self.total_exposure,
                'win_rate': win_rate,
                'total_trades': total_trades,
                'winning_trades': self.risk_metrics['winning_trades'],
                'losing_trades': self.risk_metrics['losing_trades']
            }

        except Exception as e:
            logger.error(f"Error getting risk metrics: {e}")
            return {}


# Test integration
if __name__ == '__main__':
    """
    Test risk-aware portfolio integration.
    """
    logging.basicConfig(level=logging.INFO)

    try:
        # Test setup would require full event system
        logger.info("✅ RiskAwarePortfolio module loaded successfully")
        logger.info("Integration test would require full event system setup")

    except Exception as e:
        logger.error(f"❌ Integration test failed: {e}")
        raise
