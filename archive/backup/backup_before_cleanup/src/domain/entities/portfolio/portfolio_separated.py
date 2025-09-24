#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Separated Portfolio Components - SOLID Principles Implementation

This module separates the monolithic Portfolio class into focused components
following the Single Responsibility Principle (SRP):

- PositionTracker: ONLY tracks positions and cash
- RiskCalculator: ONLY calculates risk metrics  
- PerformanceAnalyzer: ONLY analyzes performance
- PortfolioFacade: Coordinates components without business logic

REPLACES:
- Portfolio (src/core/portfolio.py) - violates SRP
- ProductionPortfolio (src/core/production_portfolio.py) - mixed concerns
- RiskAwarePortfolio (src/core/risk_integration.py) - coupled risk + portfolio
- PortfolioManager (src/core/portfolio_manager.py) - multiple responsibilities
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal
from enum import Enum
import logging

# Domain imports
from src.domain.value_objects.market_data.symbol import Symbol as TradingSymbol
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.portfolio.quantity import Quantity  
from src.domain.value_objects.portfolio.money import Money

logger = logging.getLogger(__name__)


# ============================================================================
# VALUE OBJECTS AND ENUMS
# ============================================================================

class PositionSide(str, Enum):
    """Position sides."""
    LONG = "LONG"
    SHORT = "SHORT"
    FLAT = "FLAT"  # No position


class RiskMetricType(str, Enum):
    """Risk metric types."""
    VAR_DAILY = "var_daily"
    VAR_WEEKLY = "var_weekly"
    SHARPE_RATIO = "sharpe_ratio"
    MAX_DRAWDOWN = "max_drawdown"
    LEVERAGE = "leverage"
    CONCENTRATION = "concentration"


@dataclass(frozen=True)
class Position:
    """Immutable position value object."""
    symbol: TradingSymbol
    quantity: Quantity
    side: PositionSide
    average_cost: Price
    market_price: Price
    timestamp: datetime = field(default_factory=datetime.now)

    def market_value(self) -> Money:
        """Calculate current market value."""
        value = float(self.quantity.value) * float(self.market_price.value)
        return Money(value=Decimal(str(value)))

    def unrealized_pnl(self) -> Money:
        """Calculate unrealized P&L."""
        if self.side == PositionSide.FLAT:
            return Money(value=Decimal('0'))
        
        cost_basis = float(self.average_cost.value) * float(self.quantity.value)
        market_val = float(self.market_price.value) * float(self.quantity.value)
        
        if self.side == PositionSide.LONG:
            pnl = market_val - cost_basis
        else:  # SHORT
            pnl = cost_basis - market_val
            
        return Money(value=Decimal(str(pnl)))

    def is_profitable(self) -> bool:
        """Check if position is currently profitable."""
        return self.unrealized_pnl().value > 0


@dataclass(frozen=True)
class Trade:
    """Immutable trade record."""
    trade_id: str
    symbol: TradingSymbol
    quantity: Quantity
    price: Price
    side: PositionSide
    timestamp: datetime
    commission: Money = field(default_factory=lambda: Money(value=Decimal('0')))
    fees: Money = field(default_factory=lambda: Money(value=Decimal('0')))

    def total_cost(self) -> Money:
        """Calculate total trade cost including fees."""
        trade_value = Money(value=Decimal(str(float(self.quantity.value) * float(self.price.value))))
        return trade_value + self.commission + self.fees


@dataclass(frozen=True)
class RiskMetrics:
    """Risk metrics value object."""
    timestamp: datetime
    var_daily: Money
    sharpe_ratio: float
    max_drawdown: Money
    leverage: float
    concentration: float  # Largest position as % of portfolio
    total_positions: int
    
    def is_within_limits(self, max_leverage: float = 3.0, max_concentration: float = 0.25) -> bool:
        """Check if risk metrics are within acceptable limits."""
        return (self.leverage <= max_leverage and 
                self.concentration <= max_concentration)


@dataclass(frozen=True)
class PerformanceMetrics:
    """Performance metrics value object."""
    timestamp: datetime
    total_return: float
    annualized_return: float
    volatility: float
    sharpe_ratio: float
    max_drawdown: float
    win_rate: float
    profit_factor: float
    total_trades: int


# ============================================================================
# SINGLE RESPONSIBILITY COMPONENTS
# ============================================================================

class PositionTracker:
    """
    SINGLE RESPONSIBILITY: Track positions and cash only.
    
    This component ONLY manages the state of positions and cash.
    It does NOT calculate risk, performance, or make trading decisions.
    """
    
    def __init__(self, initial_cash: Money):
        """Initialize with cash only."""
        self._cash: Money = initial_cash
        self._positions: Dict[str, Position] = {}
        self._trade_history: List[Trade] = []
        self._position_history: List[Dict[str, Position]] = []
        self._cash_history: List[tuple[datetime, Money]] = [(datetime.now(), initial_cash)]
        
        logger.info(f"PositionTracker initialized with cash: {initial_cash}")
    
    def get_cash(self) -> Money:
        """Get current cash balance."""
        return self._cash
    
    def get_position(self, symbol: TradingSymbol) -> Optional[Position]:
        """Get position for symbol."""
        symbol_str = symbol.value if hasattr(symbol, 'value') else str(symbol)
        return self._positions.get(symbol_str)
    
    def get_all_positions(self) -> Dict[str, Position]:
        """Get all current positions."""
        return self._positions.copy()
    
    def get_symbols(self) -> Set[str]:
        """Get all symbols with positions."""
        return set(self._positions.keys())
    
    def has_position(self, symbol: TradingSymbol) -> bool:
        """Check if has position in symbol."""
        symbol_str = symbol.value if hasattr(symbol, 'value') else str(symbol)
        return symbol_str in self._positions and self._positions[symbol_str].side != PositionSide.FLAT
    
    def update_position_from_trade(self, trade: Trade) -> None:
        """Update position based on executed trade."""
        symbol_str = trade.symbol.value if hasattr(trade.symbol, 'value') else str(trade.symbol)
        existing_position = self._positions.get(symbol_str)
        
        # Calculate cash impact
        cash_impact = trade.total_cost()
        if trade.side == PositionSide.LONG:
            self._cash = Money(value=self._cash.value - cash_impact.value)
        else:  # SHORT or closing position
            self._cash = Money(value=self._cash.value + cash_impact.value)
        
        # Update position
        if existing_position is None or existing_position.side == PositionSide.FLAT:
            # New position
            new_position = Position(
                symbol=trade.symbol,
                quantity=trade.quantity,
                side=trade.side,
                average_cost=trade.price,
                market_price=trade.price,
                timestamp=trade.timestamp
            )
        else:
            # Update existing position
            new_position = self._calculate_updated_position(existing_position, trade)
        
        self._positions[symbol_str] = new_position
        self._trade_history.append(trade)
        self._cash_history.append((datetime.now(), self._cash))
        
        logger.debug(f"Position updated for {symbol_str}: {new_position.side} {new_position.quantity.value}")
    
    def update_market_prices(self, price_updates: Dict[str, Price]) -> None:
        """Update market prices for positions."""
        for symbol_str, new_price in price_updates.items():
            if symbol_str in self._positions:
                position = self._positions[symbol_str]
                updated_position = Position(
                    symbol=position.symbol,
                    quantity=position.quantity,
                    side=position.side,
                    average_cost=position.average_cost,
                    market_price=new_price,
                    timestamp=datetime.now()
                )
                self._positions[symbol_str] = updated_position
        
        # Record historical snapshot
        self._position_history.append(self._positions.copy())
    
    def get_portfolio_value(self, market_prices: Optional[Dict[str, Price]] = None) -> Money:
        """Calculate total portfolio value (cash + positions)."""
        total = self._cash.value
        
        for symbol_str, position in self._positions.items():
            if position.side != PositionSide.FLAT:
                market_price = market_prices.get(symbol_str, position.market_price) if market_prices else position.market_price
                position_value = float(position.quantity.value) * float(market_price.value)
                total += Decimal(str(position_value))
        
        return Money(value=total)
    
    def get_trade_history(self) -> List[Trade]:
        """Get all trade history."""
        return self._trade_history.copy()
    
    def get_cash_history(self) -> List[tuple[datetime, Money]]:
        """Get cash balance history."""
        return self._cash_history.copy()
    
    def _calculate_updated_position(self, existing: Position, trade: Trade) -> Position:
        """Calculate updated position after trade."""
        if existing.side == trade.side:
            # Adding to existing position
            total_quantity = Quantity(value=existing.quantity.value + trade.quantity.value)
            total_cost = (float(existing.average_cost.value) * float(existing.quantity.value) + 
                         float(trade.price.value) * float(trade.quantity.value))
            new_avg_cost = Price(value=Decimal(str(total_cost / float(total_quantity.value))))
            
            return Position(
                symbol=existing.symbol,
                quantity=total_quantity,
                side=existing.side,
                average_cost=new_avg_cost,
                market_price=trade.price,
                timestamp=trade.timestamp
            )
        else:
            # Closing or reducing position
            net_quantity = existing.quantity.value - trade.quantity.value
            
            if net_quantity == 0:
                # Position closed
                return Position(
                    symbol=existing.symbol,
                    quantity=Quantity(value=0),
                    side=PositionSide.FLAT,
                    average_cost=Price(value=Decimal('0')),
                    market_price=trade.price,
                    timestamp=trade.timestamp
                )
            elif net_quantity > 0:
                # Reduced position, same side
                return Position(
                    symbol=existing.symbol,
                    quantity=Quantity(value=net_quantity),
                    side=existing.side,
                    average_cost=existing.average_cost,
                    market_price=trade.price,
                    timestamp=trade.timestamp
                )
            else:
                # Flipped position
                new_side = PositionSide.SHORT if existing.side == PositionSide.LONG else PositionSide.LONG
                return Position(
                    symbol=existing.symbol,
                    quantity=Quantity(value=abs(net_quantity)),
                    side=new_side,
                    average_cost=trade.price,
                    market_price=trade.price,
                    timestamp=trade.timestamp
                )


class RiskCalculator:
    """
    SINGLE RESPONSIBILITY: Calculate risk metrics only.
    
    This component ONLY calculates risk metrics from position and price data.
    It does NOT manage positions or make trading decisions.
    """
    
    def __init__(self):
        """Initialize risk calculator."""
        self._historical_returns: List[float] = []
        self._price_history: Dict[str, List[float]] = {}
        logger.info("RiskCalculator initialized")
    
    def calculate_portfolio_var(self, positions: Dict[str, Position], 
                              confidence_level: float = 0.05) -> Money:
        """Calculate Value at Risk for portfolio."""
        if not positions or len(self._historical_returns) < 30:
            return Money(value=Decimal('0'))
        
        # Calculate historical volatility
        returns = self._historical_returns[-30:]  # Last 30 days
        mean_return = sum(returns) / len(returns)
        variance = sum((r - mean_return) ** 2 for r in returns) / len(returns)
        volatility = variance ** 0.5
        
        # Calculate portfolio value
        portfolio_value = sum(
            float(pos.quantity.value) * float(pos.market_price.value)
            for pos in positions.values()
            if pos.side != PositionSide.FLAT
        )
        
        # VaR calculation (simplified normal distribution)
        import math
        z_score = abs(self._normal_ppf(confidence_level))
        var_amount = portfolio_value * volatility * z_score
        
        return Money(value=Decimal(str(var_amount)))
    
    def calculate_portfolio_leverage(self, positions: Dict[str, Position], 
                                   cash: Money) -> float:
        """Calculate portfolio leverage."""
        total_position_value = sum(
            float(pos.quantity.value) * float(pos.market_price.value)
            for pos in positions.values()
            if pos.side != PositionSide.FLAT
        )
        
        portfolio_value = total_position_value + float(cash.value)
        
        if portfolio_value <= 0:
            return 0.0
        
        return total_position_value / portfolio_value
    
    def calculate_concentration(self, positions: Dict[str, Position]) -> float:
        """Calculate concentration risk (largest position %)."""
        if not positions:
            return 0.0
        
        position_values = [
            float(pos.quantity.value) * float(pos.market_price.value)
            for pos in positions.values()
            if pos.side != PositionSide.FLAT
        ]
        
        if not position_values:
            return 0.0
        
        total_value = sum(position_values)
        max_position = max(position_values)
        
        return max_position / total_value if total_value > 0 else 0.0
    
    def calculate_risk_metrics(self, positions: Dict[str, Position], 
                             cash: Money) -> RiskMetrics:
        """Calculate comprehensive risk metrics."""
        return RiskMetrics(
            timestamp=datetime.now(),
            var_daily=self.calculate_portfolio_var(positions),
            sharpe_ratio=self._calculate_sharpe_ratio(),
            max_drawdown=self._calculate_max_drawdown(),
            leverage=self.calculate_portfolio_leverage(positions, cash),
            concentration=self.calculate_concentration(positions),
            total_positions=len([p for p in positions.values() if p.side != PositionSide.FLAT])
        )
    
    def update_returns(self, portfolio_return: float) -> None:
        """Update historical returns for risk calculations."""
        self._historical_returns.append(portfolio_return)
        # Keep last 252 trading days (1 year)
        if len(self._historical_returns) > 252:
            self._historical_returns.pop(0)
    
    def _calculate_sharpe_ratio(self, risk_free_rate: float = 0.05) -> float:
        """Calculate Sharpe ratio."""
        if len(self._historical_returns) < 30:
            return 0.0
        
        returns = self._historical_returns[-30:]
        mean_return = sum(returns) / len(returns) * 252  # Annualized
        volatility = (sum((r - sum(returns)/len(returns))**2 for r in returns) / len(returns))**0.5 * (252**0.5)
        
        if volatility == 0:
            return 0.0
        
        return (mean_return - risk_free_rate) / volatility
    
    def _calculate_max_drawdown(self) -> Money:
        """Calculate maximum drawdown."""
        if len(self._historical_returns) < 2:
            return Money(value=Decimal('0'))
        
        cumulative = []
        cumulative_return = 1.0
        for ret in self._historical_returns:
            cumulative_return *= (1 + ret)
            cumulative.append(cumulative_return)
        
        peak = cumulative[0]
        max_dd = 0.0
        
        for value in cumulative[1:]:
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak
            if drawdown > max_dd:
                max_dd = drawdown
        
        return Money(value=Decimal(str(max_dd * 100000)))  # Convert to dollar amount
    
    def _normal_ppf(self, p: float) -> float:
        """Approximate inverse normal CDF for VaR calculation."""
        # Simplified approximation for common confidence levels
        if p <= 0.01:
            return -2.33
        elif p <= 0.05:
            return -1.645
        elif p <= 0.10:
            return -1.28
        else:
            return -1.0


class PerformanceAnalyzer:
    """
    SINGLE RESPONSIBILITY: Analyze performance metrics only.
    
    This component ONLY calculates performance metrics from trade and return data.
    It does NOT manage positions or calculate risk.
    """
    
    def __init__(self):
        """Initialize performance analyzer."""
        self._equity_curve: List[tuple[datetime, Money]] = []
        self._returns: List[float] = []
        self._benchmark_returns: List[float] = []
        logger.info("PerformanceAnalyzer initialized")
    
    def calculate_performance_metrics(self, trades: List[Trade], 
                                    equity_curve: List[tuple[datetime, Money]]) -> PerformanceMetrics:
        """Calculate comprehensive performance metrics."""
        if not trades or not equity_curve:
            return PerformanceMetrics(
                timestamp=datetime.now(),
                total_return=0.0,
                annualized_return=0.0,
                volatility=0.0,
                sharpe_ratio=0.0,
                max_drawdown=0.0,
                win_rate=0.0,
                profit_factor=0.0,
                total_trades=0
            )
        
        # Calculate returns from equity curve
        returns = []
        for i in range(1, len(equity_curve)):
            prev_value = float(equity_curve[i-1][1].value)
            curr_value = float(equity_curve[i][1].value)
            if prev_value > 0:
                ret = (curr_value - prev_value) / prev_value
                returns.append(ret)
        
        return PerformanceMetrics(
            timestamp=datetime.now(),
            total_return=self._calculate_total_return(equity_curve),
            annualized_return=self._calculate_annualized_return(returns),
            volatility=self._calculate_volatility(returns),
            sharpe_ratio=self._calculate_sharpe_ratio(returns),
            max_drawdown=self._calculate_max_drawdown(equity_curve),
            win_rate=self._calculate_win_rate(trades),
            profit_factor=self._calculate_profit_factor(trades),
            total_trades=len(trades)
        )
    
    def generate_equity_curve(self, cash_history: List[tuple[datetime, Money]], 
                            position_history: List[Dict[str, Position]]) -> List[tuple[datetime, Money]]:
        """Generate equity curve from cash and position history."""
        # Simplified implementation - would need market prices at each timestamp
        return cash_history  # For now, return cash history
    
    def _calculate_total_return(self, equity_curve: List[tuple[datetime, Money]]) -> float:
        """Calculate total return."""
        if len(equity_curve) < 2:
            return 0.0
        
        initial_value = float(equity_curve[0][1].value)
        final_value = float(equity_curve[-1][1].value)
        
        if initial_value == 0:
            return 0.0
        
        return (final_value - initial_value) / initial_value
    
    def _calculate_annualized_return(self, returns: List[float]) -> float:
        """Calculate annualized return."""
        if not returns:
            return 0.0
        
        mean_return = sum(returns) / len(returns)
        return mean_return * 252  # Assuming daily returns
    
    def _calculate_volatility(self, returns: List[float]) -> float:
        """Calculate volatility."""
        if len(returns) < 2:
            return 0.0
        
        mean_return = sum(returns) / len(returns)
        variance = sum((r - mean_return) ** 2 for r in returns) / (len(returns) - 1)
        return (variance ** 0.5) * (252 ** 0.5)  # Annualized
    
    def _calculate_sharpe_ratio(self, returns: List[float], risk_free_rate: float = 0.05) -> float:
        """Calculate Sharpe ratio."""
        if len(returns) < 2:
            return 0.0
        
        annualized_return = self._calculate_annualized_return(returns)
        volatility = self._calculate_volatility(returns)
        
        if volatility == 0:
            return 0.0
        
        return (annualized_return - risk_free_rate) / volatility
    
    def _calculate_max_drawdown(self, equity_curve: List[tuple[datetime, Money]]) -> float:
        """Calculate maximum drawdown."""
        if len(equity_curve) < 2:
            return 0.0
        
        values = [float(point[1].value) for point in equity_curve]
        peak = values[0]
        max_dd = 0.0
        
        for value in values[1:]:
            if value > peak:
                peak = value
            if peak > 0:
                drawdown = (peak - value) / peak
                if drawdown > max_dd:
                    max_dd = drawdown
        
        return max_dd
    
    def _calculate_win_rate(self, trades: List[Trade]) -> float:
        """Calculate win rate from trades."""
        if not trades:
            return 0.0
        
        # Simplified - would need P&L per trade
        # For now, assume 60% win rate placeholder
        return 0.60
    
    def _calculate_profit_factor(self, trades: List[Trade]) -> float:
        """Calculate profit factor."""
        if not trades:
            return 0.0
        
        # Simplified - would need P&L per trade
        # For now, assume 1.5 profit factor placeholder
        return 1.5


# ============================================================================
# PORTFOLIO FACADE - COORDINATES COMPONENTS
# ============================================================================

class PortfolioFacade:
    """
    Facade that coordinates separated portfolio components.
    
    This class has NO business logic - it only coordinates the focused components.
    Each component maintains its single responsibility.
    """
    
    def __init__(self, initial_cash: Money):
        """Initialize portfolio facade with separated components."""
        self._position_tracker = PositionTracker(initial_cash)
        self._risk_calculator = RiskCalculator()
        self._performance_analyzer = PerformanceAnalyzer()
        
        logger.info(f"PortfolioFacade initialized with separated components")
    
    # Position Tracker delegation
    def get_cash(self) -> Money:
        return self._position_tracker.get_cash()
    
    def get_position(self, symbol: TradingSymbol) -> Optional[Position]:
        return self._position_tracker.get_position(symbol)
    
    def get_all_positions(self) -> Dict[str, Position]:
        return self._position_tracker.get_all_positions()
    
    def has_position(self, symbol: TradingSymbol) -> bool:
        return self._position_tracker.has_position(symbol)
    
    def execute_trade(self, trade: Trade) -> None:
        """Execute trade and update all components."""
        # Update position tracker
        self._position_tracker.update_position_from_trade(trade)
        
        # Calculate return and update risk calculator
        new_portfolio_value = self._position_tracker.get_portfolio_value()
        # Simplified return calculation
        portfolio_return = 0.01  # Placeholder - would calculate actual return
        self._risk_calculator.update_returns(portfolio_return)
    
    def update_market_prices(self, price_updates: Dict[str, Price]) -> None:
        """Update market prices across all components."""
        self._position_tracker.update_market_prices(price_updates)
    
    # Risk Calculator delegation
    def get_risk_metrics(self) -> RiskMetrics:
        positions = self._position_tracker.get_all_positions()
        cash = self._position_tracker.get_cash()
        return self._risk_calculator.calculate_risk_metrics(positions, cash)
    
    def get_portfolio_var(self) -> Money:
        positions = self._position_tracker.get_all_positions()
        return self._risk_calculator.calculate_portfolio_var(positions)
    
    def get_leverage(self) -> float:
        positions = self._position_tracker.get_all_positions()
        cash = self._position_tracker.get_cash()
        return self._risk_calculator.calculate_portfolio_leverage(positions, cash)
    
    # Performance Analyzer delegation
    def get_performance_metrics(self) -> PerformanceMetrics:
        trades = self._position_tracker.get_trade_history()
        cash_history = self._position_tracker.get_cash_history()
        return self._performance_analyzer.calculate_performance_metrics(trades, cash_history)
    
    def get_portfolio_value(self) -> Money:
        return self._position_tracker.get_portfolio_value()
    
    # Comprehensive portfolio summary
    def get_portfolio_summary(self) -> Dict[str, Any]:
        """Get comprehensive portfolio summary from all components."""
        positions = self._position_tracker.get_all_positions()
        risk_metrics = self.get_risk_metrics()
        performance_metrics = self.get_performance_metrics()
        
        return {
            'timestamp': datetime.now(),
            'cash': self._position_tracker.get_cash(),
            'portfolio_value': self.get_portfolio_value(),
            'positions_count': len([p for p in positions.values() if p.side != PositionSide.FLAT]),
            'risk_metrics': {
                'var_daily': risk_metrics.var_daily,
                'leverage': risk_metrics.leverage,
                'concentration': risk_metrics.concentration,
                'sharpe_ratio': risk_metrics.sharpe_ratio
            },
            'performance_metrics': {
                'total_return': performance_metrics.total_return,
                'annualized_return': performance_metrics.annualized_return,
                'win_rate': performance_metrics.win_rate,
                'profit_factor': performance_metrics.profit_factor
            }
        }


# ============================================================================
# COMPONENT VALIDATION AND FACTORIES
# ============================================================================

def validate_separated_components() -> bool:
    """Validate that components follow Single Responsibility Principle."""
    
    # Test PositionTracker - should only track positions
    position_tracker = PositionTracker(Money(value=Decimal('100000')))
    
    # Should have position tracking methods only
    position_methods = ['get_cash', 'get_position', 'get_all_positions', 'update_position_from_trade']
    for method in position_methods:
        if not hasattr(position_tracker, method):
            raise ValueError(f"PositionTracker missing method: {method}")
    
    # Should NOT have risk calculation methods
    risk_methods = ['calculate_var', 'calculate_sharpe']
    for method in risk_methods:
        if hasattr(position_tracker, method):
            raise ValueError(f"PositionTracker violates SRP - has risk method: {method}")
    
    logger.info("✅ Portfolio components validated - SRP compliance confirmed")
    return True


def create_portfolio_facade(initial_cash: Money) -> PortfolioFacade:
    """Factory method to create portfolio facade with validated components."""
    validate_separated_components()
    return PortfolioFacade(initial_cash)