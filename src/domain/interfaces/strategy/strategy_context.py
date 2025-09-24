#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Strategy Context Value Object

Pure domain representation of strategy execution context.
Contains all information a strategy needs to make decisions.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List
from enum import Enum
from datetime import datetime
from decimal import Decimal

from src.domain.value_objects.market_data.timestamp import Timestamp
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.money import Money


class TradingMode(str, Enum):
    """Trading execution modes."""
    BACKTEST = "BACKTEST"
    PAPER = "PAPER"
    LIVE = "LIVE"


@dataclass(frozen=True)
class PortfolioSnapshot:
    """Immutable portfolio state snapshot."""
    total_value: Money
    cash_balance: Money
    positions: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    unrealized_pnl: Money = field(default=Money.zero())
    realized_pnl: Money = field(default=Money.zero())


@dataclass(frozen=True)  
class StrategyContext:
    """
    Immutable context providing strategies with execution environment information.
    
    Contains all data a strategy needs to make informed decisions,
    without exposing infrastructure details.
    """
    
    # Execution environment
    trading_mode: TradingMode
    current_timestamp: Timestamp
    
    # Strategy configuration
    strategy_config: Dict[str, Any] = field(default_factory=dict)
    
    # Portfolio information
    portfolio: Optional[PortfolioSnapshot] = None
    
    # Market context
    symbols: List[Symbol] = field(default_factory=list)
    
    # Session information
    session_id: str = ""
    run_id: str = ""
    
    # Performance tracking
    signals_generated: int = 0
    signals_executed: int = 0
    
    # Additional metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def is_backtest_mode(self) -> bool:
        """Check if running in backtest mode."""
        return self.trading_mode == TradingMode.BACKTEST
    
    def is_paper_mode(self) -> bool:
        """Check if running in paper trading mode."""
        return self.trading_mode == TradingMode.PAPER
    
    def is_live_mode(self) -> bool:
        """Check if running in live trading mode."""
        return self.trading_mode == TradingMode.LIVE
    
    def has_portfolio(self) -> bool:
        """Check if portfolio information is available."""
        return self.portfolio is not None
    
    def get_position_size(self, symbol: Symbol) -> Decimal:
        """Get current position size for symbol."""
        if not self.has_portfolio():
            return Decimal('0')
        
        position_data = self.portfolio.positions.get(symbol.value, {})
        return Decimal(str(position_data.get('quantity', 0)))
    
    def get_cash_balance(self) -> Money:
        """Get current cash balance."""
        if not self.has_portfolio():
            return Money.zero()
        
        return self.portfolio.cash_balance
    
    def has_open_position(self, symbol: Symbol) -> bool:
        """Check if there's an open position for symbol."""
        return self.get_position_size(symbol) != Decimal('0')
    
    def get_strategy_parameter(self, key: str, default: Any = None) -> Any:
        """Get strategy configuration parameter."""
        return self.strategy_config.get(key, default)
    
    def with_updated_portfolio(self, portfolio: PortfolioSnapshot) -> 'StrategyContext':
        """Create new context with updated portfolio (immutable update)."""
        return StrategyContext(
            trading_mode=self.trading_mode,
            current_timestamp=self.current_timestamp,
            strategy_config=self.strategy_config,
            portfolio=portfolio,
            symbols=self.symbols,
            session_id=self.session_id,
            run_id=self.run_id,
            signals_generated=self.signals_generated,
            signals_executed=self.signals_executed,
            metadata=self.metadata
        )
    
    def with_signal_generated(self) -> 'StrategyContext':
        """Create new context with incremented signal count."""
        return StrategyContext(
            trading_mode=self.trading_mode,
            current_timestamp=self.current_timestamp,
            strategy_config=self.strategy_config,
            portfolio=self.portfolio,
            symbols=self.symbols,
            session_id=self.session_id,
            run_id=self.run_id,
            signals_generated=self.signals_generated + 1,
            signals_executed=self.signals_executed,
            metadata=self.metadata
        )

