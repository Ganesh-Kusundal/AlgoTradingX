#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Backtest Orchestrator

Pure application service for orchestrating backtest workflows.
NO infrastructure dependencies - only business workflow orchestration.
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from dataclasses import dataclass

from src.domain.interfaces.strategy import IStrategy, TradingSignal, StrategyContext, Bar
from src.domain.services.portfolio import PortfolioCalculationService
from src.application.ports.data import MarketDataPort
from src.application.ports.portfolio import PortfolioPort

logger = logging.getLogger(__name__)


@dataclass
class BacktestConfiguration:
    """Backtest configuration parameters."""
    symbols: List[str]
    start_date: str
    end_date: str
    initial_capital: float
    strategy_config: Dict[str, Any]
    risk_parameters: Dict[str, Any]
    
    def validate(self) -> List[str]:
        """Validate configuration parameters."""
        errors = []
        
        if not self.symbols:
            errors.append("Symbols list cannot be empty")
            
        if self.initial_capital <= 0:
            errors.append("Initial capital must be positive")
            
        try:
            datetime.strptime(self.start_date, '%Y-%m-%d')
            datetime.strptime(self.end_date, '%Y-%m-%d')
        except ValueError:
            errors.append("Dates must be in YYYY-MM-DD format")
            
        return errors


@dataclass
class BacktestResult:
    """Complete backtest results."""
    configuration: BacktestConfiguration
    final_portfolio_value: float
    total_return: float
    total_return_percent: float
    signals_generated: int
    signals_executed: int
    execution_rate: float
    trades_count: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    sharpe_ratio: Optional[float]
    max_drawdown: float
    execution_time_seconds: float
    errors: List[str]
    daily_returns: List[float]
    position_history: List[Dict[str, Any]]


class BacktestOrchestrator:
    """
    Pure application service for orchestrating backtests.
    
    Responsibilities:
    - Coordinate backtest workflow
    - Validate configuration
    - Orchestrate strategy execution 
    - Aggregate results
    - Handle errors and edge cases
    
    NO infrastructure dependencies - only orchestration logic.
    """
    
    def __init__(self,
                 market_data_port: MarketDataPort,
                 portfolio_port: PortfolioPort,
                 portfolio_calc_service: PortfolioCalculationService):
        """
        Initialize orchestrator with dependency-injected ports.
        
        Args:
            market_data_port: Port for accessing market data
            portfolio_port: Port for portfolio operations
            portfolio_calc_service: Domain service for calculations
        """
        self._market_data_port = market_data_port
        self._portfolio_port = portfolio_port
        self._portfolio_calc_service = portfolio_calc_service
        
        logger.info("BacktestOrchestrator initialized")
    
    async def execute_backtest(self,
                              strategy: IStrategy,
                              config: BacktestConfiguration) -> BacktestResult:
        """
        Execute complete backtest workflow.
        
        Pure orchestration logic:
        1. Validate configuration
        2. Initialize strategy and portfolio
        3. Process market data chronologically
        4. Execute signals
        5. Calculate performance metrics
        6. Return comprehensive results
        
        Args:
            strategy: Strategy to test
            config: Backtest configuration
            
        Returns:
            Complete backtest results
        """
        start_time = datetime.now()
        logger.info(f"Starting backtest for {len(config.symbols)} symbols")
        
        # 1. Validate configuration
        config_errors = config.validate()
        if config_errors:
            return BacktestResult(
                configuration=config,
                final_portfolio_value=config.initial_capital,
                total_return=0.0,
                total_return_percent=0.0,
                signals_generated=0,
                signals_executed=0,
                execution_rate=0.0,
                trades_count=0,
                winning_trades=0,
                losing_trades=0,
                win_rate=0.0,
                sharpe_ratio=None,
                max_drawdown=0.0,
                execution_time_seconds=0.0,
                errors=config_errors,
                daily_returns=[],
                position_history=[]
            )
        
        # 2. Initialize portfolio
        portfolio_id = await self._portfolio_port.create_portfolio(
            initial_cash=config.initial_capital
        )
        
        # 3. Initialize strategy
        context = StrategyContext(
            trading_mode="BACKTEST",
            current_timestamp=datetime.strptime(config.start_date, '%Y-%m-%d'),
            strategy_config=config.strategy_config,
            symbols=config.symbols,
            session_id=f"backtest_{start_time.isoformat()}"
        )
        
        strategy.initialize(context)
        
        # 4. Process market data and execute strategy
        signals_generated = 0
        signals_executed = 0
        daily_returns = []
        position_history = []
        errors = []
        
        try:
            # Get market data for date range
            market_data = await self._market_data_port.get_historical_data(
                symbols=config.symbols,
                start_date=config.start_date,
                end_date=config.end_date,
                timeframe="1d"  # Daily bars
            )
            
            # Process each trading day
            for trading_day in market_data:
                # Update context with current day
                current_context = context.with_updated_timestamp(trading_day.date)
                
                # Get portfolio snapshot
                portfolio_snapshot = await self._portfolio_port.get_portfolio_snapshot(portfolio_id)
                current_context = current_context.with_updated_portfolio(portfolio_snapshot)
                
                # Process each symbol's bar data
                for bar in trading_day.bars:
                    # Generate signals from strategy
                    signals = strategy.on_bar(bar, current_context)
                    signals_generated += len(signals)
                    
                    # Execute signals
                    for signal in signals:
                        if self._should_execute_signal(signal, current_context):
                            try:
                                await self._execute_signal(signal, portfolio_id, bar)
                                signals_executed += 1
                            except Exception as e:
                                errors.append(f"Signal execution failed: {str(e)}")
                
                # Calculate daily return
                updated_portfolio = await self._portfolio_port.get_portfolio_snapshot(portfolio_id)
                daily_return = self._calculate_daily_return(
                    updated_portfolio.total_value, 
                    config.initial_capital
                )
                daily_returns.append(daily_return)
                
                # Record position history
                position_history.append({
                    'date': trading_day.date.isoformat(),
                    'portfolio_value': float(updated_portfolio.total_value.value),
                    'cash_balance': float(updated_portfolio.cash_balance.value),
                    'positions_count': len(updated_portfolio.positions)
                })
        
        except Exception as e:
            errors.append(f"Backtest execution error: {str(e)}")
            logger.error(f"Backtest failed: {str(e)}")
        
        # 5. Calculate final results
        final_portfolio = await self._portfolio_port.get_portfolio_snapshot(portfolio_id)
        execution_time = (datetime.now() - start_time).total_seconds()
        
        result = self._calculate_final_metrics(
            config=config,
            final_portfolio_value=float(final_portfolio.total_value.value),
            signals_generated=signals_generated,
            signals_executed=signals_executed,
            daily_returns=daily_returns,
            position_history=position_history,
            execution_time=execution_time,
            errors=errors
        )
        
        logger.info(f"Backtest completed: {result.total_return_percent:.2f}% return")
        return result
    
    def _should_execute_signal(self, 
                              signal: TradingSignal, 
                              context: StrategyContext) -> bool:
        """
        Business rules for signal execution.
        
        Args:
            signal: Trading signal to evaluate
            context: Current strategy context
            
        Returns:
            True if signal should be executed
        """
        # Rule 1: Signal must be actionable
        if not signal.is_actionable():
            return False
        
        # Rule 2: Must have sufficient cash (for buy signals)
        if signal.signal_type in ["BUY", "LONG"] and signal.entry_price:
            if not context.has_portfolio():
                return False
            
            required_cash = signal.entry_price.value * Decimal('100')  # Default position size
            if context.get_cash_balance().value < required_cash:
                return False
        
        # Rule 3: Must have position (for sell signals) 
        if signal.signal_type in ["SELL", "EXIT"]:
            if not context.has_open_position(signal.symbol):
                return False
        
        return True
    
    async def _execute_signal(self, 
                             signal: TradingSignal, 
                             portfolio_id: str, 
                             current_bar: Bar) -> None:
        """
        Execute trading signal through portfolio port.
        
        Args:
            signal: Signal to execute
            portfolio_id: Portfolio identifier
            current_bar: Current market bar for execution price
        """
        # Use current bar close price if signal doesn't specify entry price
        execution_price = signal.entry_price or current_bar.close_price
        
        # Default position sizing (could be enhanced with position sizing service)
        quantity = 100  # Fixed quantity for now
        
        if signal.signal_type in ["BUY", "LONG"]:
            await self._portfolio_port.buy_position(
                portfolio_id=portfolio_id,
                symbol=signal.symbol,
                quantity=quantity,
                price=execution_price
            )
        elif signal.signal_type in ["SELL", "EXIT"]:
            await self._portfolio_port.sell_position(
                portfolio_id=portfolio_id,
                symbol=signal.symbol,
                quantity=quantity,
                price=execution_price
            )
    
    def _calculate_daily_return(self, current_value: float, initial_capital: float) -> float:
        """Calculate daily return percentage."""
        return ((current_value - initial_capital) / initial_capital) * 100
    
    def _calculate_final_metrics(self,
                                config: BacktestConfiguration,
                                final_portfolio_value: float,
                                signals_generated: int,
                                signals_executed: int,
                                daily_returns: List[float],
                                position_history: List[Dict[str, Any]],
                                execution_time: float,
                                errors: List[str]) -> BacktestResult:
        """Calculate comprehensive backtest metrics."""
        
        total_return = final_portfolio_value - config.initial_capital
        total_return_percent = (total_return / config.initial_capital) * 100
        execution_rate = (signals_executed / max(signals_generated, 1)) * 100
        
        # Calculate win/loss metrics from position history
        # (Simplified - would need more sophisticated calculation in production)
        winning_trades = sum(1 for day in daily_returns if day > 0)
        losing_trades = sum(1 for day in daily_returns if day < 0)
        win_rate = (winning_trades / max(len(daily_returns), 1)) * 100
        
        # Calculate max drawdown
        running_max = config.initial_capital
        max_drawdown = 0.0
        for day_data in position_history:
            current_value = day_data['portfolio_value']
            running_max = max(running_max, current_value)
            drawdown = (running_max - current_value) / running_max * 100
            max_drawdown = max(max_drawdown, drawdown)
        
        # Sharpe ratio (simplified calculation)
        if daily_returns and len(daily_returns) > 1:
            mean_return = sum(daily_returns) / len(daily_returns)
            variance = sum((r - mean_return) ** 2 for r in daily_returns) / len(daily_returns)
            std_dev = variance ** 0.5
            sharpe_ratio = (mean_return / std_dev) if std_dev > 0 else None
        else:
            sharpe_ratio = None
        
        return BacktestResult(
            configuration=config,
            final_portfolio_value=final_portfolio_value,
            total_return=total_return,
            total_return_percent=total_return_percent,
            signals_generated=signals_generated,
            signals_executed=signals_executed,
            execution_rate=execution_rate,
            trades_count=signals_executed,  # Simplified
            winning_trades=winning_trades,
            losing_trades=losing_trades,
            win_rate=win_rate,
            sharpe_ratio=sharpe_ratio,
            max_drawdown=max_drawdown,
            execution_time_seconds=execution_time,
            errors=errors,
            daily_returns=daily_returns,
            position_history=position_history
        )

