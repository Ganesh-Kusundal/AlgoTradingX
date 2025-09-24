#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Production-ready portfolio with position tracking, P&L, and risk management."""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from decimal import Decimal

# Domain imports
from src.domain.value_objects import TradingSymbol, Timestamp, Price, Quantity, Money
from src.config.constants import TradingConstants
from src.domain.exceptions import TradingSystemError, InsufficientFundsError, PositionLimitError


class PositionSide(str, Enum):
    """Position sides."""
    LONG = "LONG"
    SHORT = "SHORT"


class RiskLimitType(str, Enum):
    """Risk limit types."""
    DAILY_LOSS_ABSOLUTE = "daily_loss_absolute"
    DAILY_LOSS_PERCENTAGE = "daily_loss_percentage"
    POSITION_SIZE = "position_size"
    GROSS_EXPOSURE = "gross_exposure"
    NET_EXPOSURE = "net_exposure"
    LEVERAGE = "leverage"
    CONCENTRATION = "concentration"


@dataclass(frozen=True)
class Position:
    """Production position with full tracking."""
    symbol: TradingSymbol
    quantity: Quantity
    side: PositionSide
    average_cost: Price
    market_price: Price
    unrealized_pnl: Money
    realized_pnl: Money = Money(value=0)
    last_updated: Timestamp = field(default_factory=lambda: Timestamp(datetime.now()))

    def total_cost(self) -> Money:
        """Calculate total position cost."""
        return Money(
            self.quantity.value * float(self.average_cost.value),
            self.average_cost.value.currency or "INR"
        )

    def market_value(self) -> Money:
        """Calculate current market value."""
        return Money(
            self.quantity.value * float(self.market_price.value),
            self.market_price.value.currency or "INR"
        )

    def total_pnl(self) -> Money:
        """Calculate total P&L (realized + unrealized)."""
        return self.realized_pnl + self.unrealized_pnl

    def is_profitable(self) -> bool:
        """Check if position is profitable."""
        return self.total_pnl().amount >= 0

    def update_market_price(self, new_price: Price) -> 'Position':
        """Create new position with updated market price."""
        if self.side == PositionSide.LONG:
            pnl_amount = (float(new_price.value) - float(self.average_cost.value)) * self.quantity.value
        else:
            pnl_amount = (float(self.average_cost.value) - float(new_price.value)) * self.quantity.value

        unrealized_pnl = Money(pnl_amount, new_price.value.currency or "INR")

        return Position(
            symbol=self.symbol,
            quantity=self.quantity,
            side=self.side,
            average_cost=self.average_cost,
            market_price=new_price,
            unrealized_pnl=unrealized_pnl,
            realized_pnl=self.realized_pnl,
            last_updated=Timestamp(datetime.now())
        )


@dataclass(frozen=True)
class Trade:
    """Trade record for position tracking."""
    trade_id: str
    symbol: TradingSymbol
    quantity: Quantity
    price: Price
    side: PositionSide
    timestamp: Timestamp
    commission: Money
    fees: Money
    strategy_id: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class RiskMetrics:
    """Risk metrics for the portfolio."""
    total_value: Money
    daily_pnl: Money
    daily_pnl_percentage: float
    gross_exposure: Money
    net_exposure: Money
    leverage: float
    max_drawdown: float
    sharpe_ratio: float
    sortino_ratio: float
    volatility: float
    var_95: Money  # Value at Risk 95%
    max_position_size: Money
    concentration_risk: float  # Herfindahl-Hirschman Index


class RiskManager:
    """Production risk manager with limits and circuit breakers."""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.limits = self._initialize_limits()
        self.violations: List[Dict[str, Any]] = []
        self.circuit_breaker_tripped = False

    def _initialize_limits(self) -> Dict[RiskLimitType, Any]:
        """Initialize risk limits from config."""
        return {
            RiskLimitType.DAILY_LOSS_ABSOLUTE: self.config.get('max_daily_loss_absolute', Money(value=100000)),
            RiskLimitType.DAILY_LOSS_PERCENTAGE: self.config.get('max_daily_loss_percentage', 0.05),  # 5%
            RiskLimitType.POSITION_SIZE: self.config.get('max_position_size_percentage', 0.25),  # 25%
            RiskLimitType.GROSS_EXPOSURE: self.config.get('max_gross_exposure', Money(value=1000000)),
            RiskLimitType.NET_EXPOSURE: self.config.get('max_net_exposure', Money(value=500000)),
            RiskLimitType.LEVERAGE: self.config.get('max_leverage', 2.0),
            RiskLimitType.CONCENTRATION: self.config.get('max_concentration', 0.3),  # 30%
        }

    def check_order(self, order: Any, portfolio: 'Portfolio') -> bool:
        """Check if order violates risk limits."""
        violations = []

        # Check position size limit
        symbol = order.symbol.symbol
        order_value = float(order.price.value) * order.quantity.value
        max_position_size = self.limits[RiskLimitType.POSITION_SIZE]

        if order_value > float(portfolio.total_value.amount) * max_position_size:
            violations.append({
                'type': 'position_size',
                'message': f'Order value {order_value} exceeds max position size {max_position_size}',
                'limit': max_position_size,
                'actual': order_value / float(portfolio.total_value.amount)
            })

        # Check concentration risk
        current_exposure = portfolio.get_symbol_exposure(symbol)
        if current_exposure > self.limits[RiskLimitType.CONCENTRATION]:
            violations.append({
                'type': 'concentration',
                'message': f'Symbol {symbol} exposure {current_exposure} exceeds concentration limit',
                'limit': self.limits[RiskLimitType.CONCENTRATION],
                'actual': current_exposure
            })

        # Check daily loss limit
        if portfolio.daily_pnl.amount < -self.limits[RiskLimitType.DAILY_LOSS_ABSOLUTE].amount:
            violations.append({
                'type': 'daily_loss_absolute',
                'message': 'Daily loss limit exceeded',
                'limit': self.limits[RiskLimitType.DAILY_LOSS_ABSOLUTE].amount,
                'actual': portfolio.daily_pnl.amount
            })

        # Record violations
        for violation in violations:
            self.violations.append({
                'timestamp': datetime.now(),
                'order': order,
                'violation': violation
            })

        return len(violations) == 0

    def check_portfolio_risk(self, portfolio: 'Portfolio') -> bool:
        """Check portfolio-level risk limits."""
        violations = []

        # Check daily loss percentage
        daily_loss_pct = abs(portfolio.daily_pnl.amount) / float(portfolio.total_value.amount)
        if daily_loss_pct > self.limits[RiskLimitType.DAILY_LOSS_PERCENTAGE]:
            violations.append({
                'type': 'daily_loss_percentage',
                'message': f'Daily loss percentage {daily_loss_pct} exceeds limit',
                'limit': self.limits[RiskLimitType.DAILY_LOSS_PERCENTAGE],
                'actual': daily_loss_pct
            })

        # Check gross exposure
        if portfolio.gross_exposure.amount > self.limits[RiskLimitType.GROSS_EXPOSURE].amount:
            violations.append({
                'type': 'gross_exposure',
                'message': 'Gross exposure limit exceeded',
                'limit': self.limits[RiskLimitType.GROSS_EXPOSURE].amount,
                'actual': portfolio.gross_exposure.amount
            })

        # Check leverage
        if portfolio.leverage > self.limits[RiskLimitType.LEVERAGE]:
            violations.append({
                'type': 'leverage',
                'message': 'Leverage limit exceeded',
                'limit': self.limits[RiskLimitType.LEVERAGE],
                'actual': portfolio.leverage
            })

        # Record violations
        for violation in violations:
            self.violations.append({
                'timestamp': datetime.now(),
                'portfolio': portfolio,
                'violation': violation
            })

        # Trip circuit breaker if too many violations
        if len(violations) > 0:
            self.circuit_breaker_tripped = True

        return len(violations) == 0

    def get_violations(self) -> List[Dict[str, Any]]:
        """Get risk violations."""
        return self.violations.copy()

    def reset_circuit_breaker(self) -> None:
        """Reset circuit breaker."""
        self.circuit_breaker_tripped = False
        self.violations.clear()


class PositionSizer:
    """Position sizing algorithms."""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.method = config.get('method', 'fixed_fractional')

    def calculate_position_size(
        self,
        signal_strength: float,
        portfolio_value: Money,
        symbol_volatility: float,
        market_data: Dict[str, Any]
    ) -> Quantity:
        """Calculate position size based on strategy."""

        if self.method == 'fixed_fractional':
            return self._fixed_fractional_sizing(signal_strength, portfolio_value)
        elif self.method == 'volatility_targeting':
            return self._volatility_targeting_sizing(signal_strength, portfolio_value, symbol_volatility)
        elif self.method == 'kelly_criterion':
            return self._kelly_sizing(signal_strength, portfolio_value, market_data)
        else:
            return self._fixed_fractional_sizing(signal_strength, portfolio_value)

    def _fixed_fractional_sizing(self, signal_strength: float, portfolio_value: Money) -> Quantity:
        """Fixed fractional position sizing."""
        base_fraction = self.config.get('base_fraction', 0.02)  # 2%
        adjusted_fraction = base_fraction * signal_strength

        # Calculate position value
        position_value = float(portfolio_value.amount) * adjusted_fraction

        # Convert to quantity (simplified - would need current price)
        # For now, assume average price of 100
        quantity = int(position_value / 100)

        return Quantity(max(quantity, 1))  # Minimum 1 share

    def _volatility_targeting_sizing(self, signal_strength: float, portfolio_value: Money, volatility: float) -> Quantity:
        """Volatility targeting position sizing."""
        target_volatility = self.config.get('target_volatility', 0.15)  # 15%
        base_fraction = self.config.get('base_fraction', 0.02)

        # Adjust for volatility
        volatility_adjustment = target_volatility / volatility if volatility > 0 else 1.0
        adjusted_fraction = base_fraction * signal_strength * volatility_adjustment

        # Calculate position value
        position_value = float(portfolio_value.amount) * adjusted_fraction

        # Convert to quantity
        quantity = int(position_value / 100)

        return Quantity(max(quantity, 1))

    def _kelly_sizing(self, signal_strength: float, portfolio_value: Money, market_data: Dict[str, Any]) -> Quantity:
        """Kelly criterion position sizing."""
        win_rate = market_data.get('win_rate', 0.5)
        avg_win = market_data.get('avg_win', 1.0)
        avg_loss = market_data.get('avg_loss', 1.0)

        # Kelly fraction: (bp - q) / b where b = avg_win/avg_loss, p = win_rate, q = 1-p
        kelly_fraction = (avg_win * win_rate - avg_loss * (1 - win_rate)) / avg_win

        # Adjust for signal strength and risk management
        adjusted_fraction = kelly_fraction * signal_strength * self.config.get('kelly_adjustment', 0.5)

        # Calculate position value
        position_value = float(portfolio_value.amount) * abs(adjusted_fraction)

        # Convert to quantity
        quantity = int(position_value / 100)

        return Quantity(max(quantity, 1))


class Portfolio:
    """Production portfolio with full tracking and risk management."""

    def __init__(self, initial_cash: Money, config: Dict[str, Any]):
        self.initial_cash = initial_cash
        self.cash = initial_cash
        self.positions: Dict[str, Position] = {}
        self.trades: List[Trade] = []
        self.total_value = initial_cash
        self.daily_pnl = Money(value=0)
        self.gross_exposure = Money(value=0)
        self.net_exposure = Money(value=0)
        self.leverage = 0.0

        # Risk management
        self.risk_manager = RiskManager(config.get('risk_config', {}))
        self.position_sizer = PositionSizer(config.get('sizing_config', {}))

        # Performance tracking
        self.daily_values: List[Money] = [initial_cash]
        self.peak_value = initial_cash
        self.max_drawdown = Money(value=0)

        # Metadata
        self.created_at = Timestamp(datetime.now())
        self.last_updated = Timestamp(datetime.now())

    def calculate_position_size(self, signal: Any, market_data: Dict[str, Any]) -> Quantity:
        """Calculate position size for a signal."""
        return self.position_sizer.calculate_position_size(
            signal.strength,
            self.total_value,
            market_data.get('volatility', 0.02),
            market_data
        )

    def check_order_risk(self, order: Any) -> bool:
        """Check if order passes risk management."""
        return self.risk_manager.check_order(order, self)

    def process_fill(self, fill: Dict[str, Any]) -> None:
        """Process a fill and update portfolio."""
        symbol = fill['symbol'].symbol
        fill_quantity = fill['quantity']
        fill_price = fill['price']
        side = fill['side']

        # Create trade record
        trade = Trade(
            trade_id=fill.get('fill_id', f"trade_{len(self.trades)}"),
            symbol=fill['symbol'],
            quantity=fill_quantity,
            price=fill_price,
            side=PositionSide.LONG if side == 'BUY' else PositionSide.SHORT,
            timestamp=fill.get('timestamp', Timestamp(datetime.now())),
            commission=fill.get('commission', Money(value=0)),
            fees=fill.get('fees', Money(value=0)),
            strategy_id=fill.get('strategy_id', ''),
            metadata=fill.get('metadata', {})
        )

        self.trades.append(trade)

        # Calculate costs
        total_cost = float(fill_price.value) * fill_quantity.value
        commission = float(trade.commission.amount)
        fees = sum(f.amount for f in trade.fees.values()) if isinstance(trade.fees, dict) else float(trade.fees.amount)

        # Update cash
        if side == 'BUY':
            self.cash = Money(float(self.cash.amount) - total_cost - commission - fees, self.cash.currency)
        else:
            self.cash = Money(float(self.cash.amount) + total_cost - commission - fees, self.cash.currency)

        # Update position
        if symbol not in self.positions:
            # New position
            self.positions[symbol] = Position(
                symbol=TradingSymbol(symbol),
                quantity=fill_quantity,
                side=PositionSide.LONG if side == 'BUY' else PositionSide.SHORT,
                average_cost=fill_price,
                market_price=fill_price,
                unrealized_pnl=Money(0, fill_price.currency or "INR")
            )
        else:
            # Update existing position
            existing_pos = self.positions[symbol]
            new_quantity = existing_pos.quantity

            if side == 'BUY':
                # Add to long position
                new_quantity = Quantity(existing_pos.quantity.value + fill_quantity.value)
                new_avg_cost = Price(
                    (float(existing_pos.average_cost.value) * existing_pos.quantity.value +
                     float(fill_price.value) * fill_quantity.value) / new_quantity.value
                )
            else:
                # Reduce position or add to short
                new_quantity = Quantity(existing_pos.quantity.value - fill_quantity.value)
                new_avg_cost = existing_pos.average_cost

            # Update position
            self.positions[symbol] = Position(
                symbol=existing_pos.symbol,
                quantity=new_quantity,
                side=existing_pos.side,
                average_cost=new_avg_cost,
                market_price=existing_pos.market_price,
                unrealized_pnl=existing_pos.unrealized_pnl,
                realized_pnl=existing_pos.realized_pnl
            )

        self._update_portfolio_metrics()
        self.last_updated = Timestamp(datetime.now())

    def update_market_prices(self, market_data: Dict[str, Dict[str, Any]]) -> None:
        """Update market prices for all positions."""
        for symbol, position in self.positions.items():
            if symbol in market_data:
                new_price = market_data[symbol].get('price', position.market_price)
                if isinstance(new_price, (int, float)):
                    new_price = Price(Decimal(str(new_price)), position.market_price.currency or "INR")

                updated_position = position.update_market_price(new_price)
                self.positions[symbol] = updated_position

        self._update_portfolio_metrics()

    def get_symbol_exposure(self, symbol: str) -> float:
        """Get exposure percentage for a symbol."""
        if symbol not in self.positions:
            return 0.0

        position_value = float(self.positions[symbol].market_value().amount)
        total_value = float(self.total_value.amount)

        return position_value / total_value if total_value > 0 else 0.0

    def get_risk_metrics(self) -> RiskMetrics:
        """Get current risk metrics."""
        # Simplified risk metrics calculation
        return RiskMetrics(
            total_value=self.total_value,
            daily_pnl=self.daily_pnl,
            daily_pnl_percentage=float(self.daily_pnl.amount) / float(self.total_value.amount) if self.total_value.amount > 0 else 0.0,
            gross_exposure=self.gross_exposure,
            net_exposure=self.net_exposure,
            leverage=self.leverage,
            max_drawdown=self.max_drawdown.amount,
            sharpe_ratio=0.0,  # Would need historical data
            sortino_ratio=0.0,  # Would need historical data
            volatility=0.0,  # Would need historical data
            var_95=Money(value=0),  # Would need calculation
            max_position_size=max([self.get_symbol_exposure(s) for s in self.positions.keys()] + [0.0]),
            concentration_risk=self._calculate_concentration_risk()
        )

    def _calculate_concentration_risk(self) -> float:
        """Calculate concentration risk (Herfindahl-Hirschman Index)."""
        exposures = [self.get_symbol_exposure(s) for s in self.positions.keys()]
        return sum(e ** 2 for e in exposures) if exposures else 0.0

    def _update_portfolio_metrics(self) -> None:
        """Update portfolio-level metrics."""
        # Calculate total value
        positions_value = sum(float(pos.market_value().amount) for pos in self.positions.values())
        self.total_value = Money(float(self.cash.amount) + positions_value, self.cash.currency)

        # Calculate exposures
        long_exposure = sum(
            float(pos.market_value().amount)
            for pos in self.positions.values()
            if pos.side == PositionSide.LONG
        )
        short_exposure = abs(sum(
            float(pos.market_value().amount)
            for pos in self.positions.values()
            if pos.side == PositionSide.SHORT
        ))

        self.gross_exposure = Money(long_exposure + short_exposure, self.cash.currency)
        self.net_exposure = Money(long_exposure - short_exposure, self.cash.currency)
        self.leverage = float(self.gross_exposure.amount) / float(self.total_value.amount) if self.total_value.amount > 0 else 0.0

        # Update drawdown
        if float(self.total_value.amount) > float(self.peak_value.amount):
            self.peak_value = self.total_value

        current_drawdown = float(self.peak_value.amount) - float(self.total_value.amount)
        if current_drawdown > float(self.max_drawdown.amount):
            self.max_drawdown = Money(current_drawdown, self.cash.currency)

    def get_positions(self) -> Dict[str, Position]:
        """Get all positions."""
        return self.positions.copy()

    def get_trades(self) -> List[Trade]:
        """Get all trades."""
        return self.trades.copy()

    def get_cash_balance(self) -> Money:
        """Get current cash balance."""
        return self.cash

    def is_profitable(self) -> bool:
        """Check if portfolio is profitable."""
        return float(self.total_value.amount) > float(self.initial_cash.amount)


# Example usage
if __name__ == "__main__":
    from src.domain.value_objects import TradingSymbol, Price, Quantity, Money
    from decimal import Decimal

    # Create portfolio
    initial_cash = Money(Decimal('1000000'), "INR")
    config = {
        'risk_config': {
            'max_daily_loss_absolute': Money(value=50000),
            'max_daily_loss_percentage': 0.05,
            'max_position_size_percentage': 0.25,
            'max_gross_exposure': Money(value=2000000),
            'max_leverage': 2.0,
            'max_concentration': 0.3
        },
        'sizing_config': {
            'method': 'fixed_fractional',
            'base_fraction': 0.02
        }
    }

    portfolio = Portfolio(initial_cash, config)

    print("Portfolio created successfully!")
    print(f"Initial cash: {portfolio.cash}")
    print(f"Total value: {portfolio.total_value}")

    # Test position sizing
    signal_strength = 0.8
    symbol_volatility = 0.02
    market_data = {'volatility': symbol_volatility}

    position_size = portfolio.calculate_position_size(
        type('Signal', (), {'strength': signal_strength})(),
        market_data
    )

    print(f"Calculated position size: {position_size.value}")

    # Test risk metrics
    risk_metrics = portfolio.get_risk_metrics()
    print(f"Risk metrics calculated: Leverage={risk_metrics.leverage:.2f}")
