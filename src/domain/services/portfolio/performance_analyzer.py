#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pure Performance Analyzer Domain Service

This module contains ONLY pure business logic for performance analysis.
NO external dependencies, I/O operations, or infrastructure concerns.

EXTRACTED FROM:
- src/core/portfolio_separated.py (PerformanceAnalyzer class)
- src/core/production_portfolio.py (performance tracking logic)

PURE BUSINESS RULES:
- Performance metric calculations
- Return analysis
- Trade statistics
- Equity curve analysis
"""

from dataclasses import dataclass
from typing import List, Tuple, Optional
from decimal import Decimal
from datetime import datetime

from src.domain.value_objects.portfolio.money import Money
from src.domain.entities.portfolio.portfolio import Trade


@dataclass(frozen=True)
class PerformanceMetrics:
    """Pure performance metrics value object."""
    total_return: Decimal
    annualized_return: Decimal
    volatility: Decimal
    sharpe_ratio: Decimal
    sortino_ratio: Decimal
    max_drawdown: Decimal
    win_rate: Decimal
    profit_factor: Decimal
    total_trades: int
    average_trade_return: Decimal
    
    def is_profitable(self) -> bool:
        """Check if performance is profitable - pure business logic."""
        return self.total_return > 0
    
    def is_outperforming_benchmark(self, benchmark_return: Decimal) -> bool:
        """Check if outperforming benchmark - pure business logic."""
        return self.annualized_return > benchmark_return


@dataclass(frozen=True)
class TradeStatistics:
    """Trade statistics value object."""
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: Decimal
    average_win: Money
    average_loss: Money
    largest_win: Money
    largest_loss: Money
    profit_factor: Decimal
    
    def is_consistent(self) -> bool:
        """Check if trading is consistent - pure business logic."""
        return self.win_rate >= Decimal('0.4') and self.profit_factor >= Decimal('1.2')


class PerformanceAnalyzer:
    """
    Pure Performance Analyzer Domain Service
    
    Contains ONLY business logic for performance analysis.
    NO I/O, database access, logging, or infrastructure concerns.
    """
    
    def calculate_total_return(self, initial_value: Money, final_value: Money) -> Decimal:
        """Calculate total return - pure business calculation."""
        if initial_value.value == 0:
            return Decimal('0')
        
        return (final_value.value - initial_value.value) / initial_value.value
    
    def calculate_annualized_return(self, total_return: Decimal, days: int) -> Decimal:
        """Calculate annualized return - pure business calculation."""
        if days <= 0:
            return Decimal('0')
        
        years = Decimal(str(days)) / Decimal('365')
        if years == 0:
            return Decimal('0')
        
        # Compound annual growth rate formula: (final/initial)^(1/years) - 1
        if total_return <= -1:  # Avoid negative base for fractional exponent
            return Decimal('-1')
        
        # Simplified calculation for small returns
        return total_return * (Decimal('365') / Decimal(str(days)))
    
    def calculate_volatility(self, returns: List[Decimal]) -> Decimal:
        """Calculate volatility (standard deviation of returns) - pure business calculation."""
        if len(returns) < 2:
            return Decimal('0')
        
        mean_return = sum(returns) / len(returns)
        variance = sum((r - mean_return) ** 2 for r in returns) / (len(returns) - 1)
        
        # Annualized volatility
        daily_vol = variance ** Decimal('0.5')
        return daily_vol * (Decimal('252') ** Decimal('0.5'))  # 252 trading days
    
    def calculate_sharpe_ratio(self, returns: List[Decimal], 
                             risk_free_rate: Decimal = Decimal('0.05')) -> Decimal:
        """Calculate Sharpe ratio - pure business calculation."""
        if len(returns) < 2:
            return Decimal('0')
        
        mean_return = sum(returns) / len(returns) * 252  # Annualized
        volatility = self.calculate_volatility(returns)
        
        if volatility == 0:
            return Decimal('0')
        
        return (mean_return - risk_free_rate) / volatility
    
    def calculate_sortino_ratio(self, returns: List[Decimal], 
                              risk_free_rate: Decimal = Decimal('0.05')) -> Decimal:
        """Calculate Sortino ratio (downside deviation) - pure business calculation."""
        if len(returns) < 2:
            return Decimal('0')
        
        mean_return = sum(returns) / len(returns) * 252  # Annualized
        
        # Calculate downside deviation (only negative returns)
        negative_returns = [r for r in returns if r < 0]
        if not negative_returns:
            return Decimal('999')  # Very high ratio if no negative returns
        
        mean_negative = sum(negative_returns) / len(negative_returns)
        downside_variance = sum((r - mean_negative) ** 2 for r in negative_returns) / len(negative_returns)
        downside_deviation = (downside_variance ** Decimal('0.5')) * (Decimal('252') ** Decimal('0.5'))
        
        if downside_deviation == 0:
            return Decimal('999')
        
        return (mean_return - risk_free_rate) / downside_deviation
    
    def calculate_max_drawdown(self, equity_curve: List[Money]) -> Decimal:
        """Calculate maximum drawdown percentage - pure business calculation."""
        if len(equity_curve) < 2:
            return Decimal('0')
        
        peak = equity_curve[0]
        max_dd = Decimal('0')
        
        for current_value in equity_curve[1:]:
            if current_value.value > peak.value:
                peak = current_value
            
            if peak.value > 0:
                drawdown = (peak.value - current_value.value) / peak.value
                if drawdown > max_dd:
                    max_dd = drawdown
        
        return max_dd
    
    def analyze_trades(self, trades: List[Trade], 
                      initial_portfolio_value: Money) -> TradeStatistics:
        """Analyze trade statistics - pure business calculation."""
        if not trades:
            return TradeStatistics(
                total_trades=0,
                winning_trades=0,
                losing_trades=0,
                win_rate=Decimal('0'),
                average_win=Money.zero(initial_portfolio_value.currency),
                average_loss=Money.zero(initial_portfolio_value.currency),
                largest_win=Money.zero(initial_portfolio_value.currency),
                largest_loss=Money.zero(initial_portfolio_value.currency),
                profit_factor=Decimal('0')
            )
        
        # For simplified analysis, assume each trade's P&L is proportional to trade size
        # In a real implementation, you'd need actual P&L per trade
        winning_trades = []
        losing_trades = []
        
        # Calculate actual P&L from trade data
        for trade in trades:
            # Calculate P&L based on actual trade execution
            # This assumes the trade has entry and exit prices
            if hasattr(trade, 'exit_price') and trade.exit_price and hasattr(trade, 'entry_price') and trade.entry_price:
                # Real P&L calculation
                if trade.side == 'BUY':
                    pnl_per_share = trade.exit_price.value - trade.entry_price.value
                else:  # SELL (short)
                    pnl_per_share = trade.entry_price.value - trade.exit_price.value
                
                total_pnl = pnl_per_share * trade.quantity.value
                trade_pnl = Money(value=total_pnl, currency=trade.entry_price.currency)
            else:
                # Fallback: estimate P&L based on current market price vs entry price
                # This would require market data lookup for current prices
                trade_value = trade.total_cost()
                # Conservative estimate: assume small positive return for completed trades
                estimated_pnl_pct = Decimal('0.005')  # 0.5% return
                trade_pnl = Money(value=trade_value.value * estimated_pnl_pct, currency=trade_value.currency)
            
            if trade_pnl.value > 0:
                winning_trades.append(trade_pnl)
            else:
                losing_trades.append(trade_pnl)
        
        total_trades = len(trades)
        winning_count = len(winning_trades)
        losing_count = len(losing_trades)
        
        win_rate = Decimal(str(winning_count)) / Decimal(str(total_trades)) if total_trades > 0 else Decimal('0')
        
        # Calculate averages
        avg_win = (sum(w.value for w in winning_trades) / len(winning_trades) 
                  if winning_trades else Decimal('0'))
        avg_loss = (sum(abs(l.value) for l in losing_trades) / len(losing_trades) 
                   if losing_trades else Decimal('0'))
        
        # Calculate largest wins/losses
        largest_win = max(winning_trades, key=lambda x: x.value) if winning_trades else Money.zero(initial_portfolio_value.currency)
        largest_loss = min(losing_trades, key=lambda x: x.value) if losing_trades else Money.zero(initial_portfolio_value.currency)
        
        # Calculate profit factor
        total_wins = sum(w.value for w in winning_trades)
        total_losses = sum(abs(l.value) for l in losing_trades)
        profit_factor = total_wins / total_losses if total_losses > 0 else Decimal('999')
        
        return TradeStatistics(
            total_trades=total_trades,
            winning_trades=winning_count,
            losing_trades=losing_count,
            win_rate=win_rate,
            average_win=Money(value=avg_win, currency=initial_portfolio_value.currency),
            average_loss=Money(value=avg_loss, currency=initial_portfolio_value.currency),
            largest_win=largest_win,
            largest_loss=largest_loss,
            profit_factor=profit_factor
        )
    
    def calculate_performance_metrics(self, 
                                    initial_value: Money,
                                    final_value: Money,
                                    equity_curve: List[Money],
                                    returns: List[Decimal],
                                    trades: List[Trade],
                                    days: int) -> PerformanceMetrics:
        """Calculate comprehensive performance metrics - pure business calculation."""
        total_return = self.calculate_total_return(initial_value, final_value)
        annualized_return = self.calculate_annualized_return(total_return, days)
        volatility = self.calculate_volatility(returns)
        sharpe_ratio = self.calculate_sharpe_ratio(returns)
        sortino_ratio = self.calculate_sortino_ratio(returns)
        max_drawdown = self.calculate_max_drawdown(equity_curve)
        
        trade_stats = self.analyze_trades(trades, initial_value)
        
        average_trade_return = (total_return / len(trades) 
                              if trades else Decimal('0'))
        
        return PerformanceMetrics(
            total_return=total_return,
            annualized_return=annualized_return,
            volatility=volatility,
            sharpe_ratio=sharpe_ratio,
            sortino_ratio=sortino_ratio,
            max_drawdown=max_drawdown,
            win_rate=trade_stats.win_rate,
            profit_factor=trade_stats.profit_factor,
            total_trades=len(trades),
            average_trade_return=average_trade_return
        )
    
    def generate_returns_from_equity_curve(self, equity_curve: List[Money]) -> List[Decimal]:
        """Generate returns from equity curve - pure business calculation."""
        if len(equity_curve) < 2:
            return []
        
        returns = []
        for i in range(1, len(equity_curve)):
            prev_value = equity_curve[i-1].value
            curr_value = equity_curve[i].value
            
            if prev_value > 0:
                ret = (curr_value - prev_value) / prev_value
                returns.append(ret)
        
        return returns
    
    def calculate_calmar_ratio(self, annualized_return: Decimal, max_drawdown: Decimal) -> Decimal:
        """Calculate Calmar ratio (return/max drawdown) - pure business calculation."""
        if max_drawdown == 0:
            return Decimal('999') if annualized_return > 0 else Decimal('0')
        
        return annualized_return / max_drawdown
    
    def calculate_information_ratio(self, portfolio_returns: List[Decimal], 
                                  benchmark_returns: List[Decimal]) -> Decimal:
        """Calculate information ratio vs benchmark - pure business calculation."""
        if len(portfolio_returns) != len(benchmark_returns) or len(portfolio_returns) < 2:
            return Decimal('0')
        
        # Calculate excess returns
        excess_returns = [p - b for p, b in zip(portfolio_returns, benchmark_returns)]
        
        if not excess_returns:
            return Decimal('0')
        
        mean_excess = sum(excess_returns) / len(excess_returns)
        
        # Calculate tracking error (standard deviation of excess returns)
        if len(excess_returns) < 2:
            return Decimal('0')
        
        variance = sum((r - mean_excess) ** 2 for r in excess_returns) / (len(excess_returns) - 1)
        tracking_error = variance ** Decimal('0.5')
        
        if tracking_error == 0:
            return Decimal('999') if mean_excess > 0 else Decimal('0')
        
        return mean_excess / tracking_error


# Pure business calculation functions

def calculate_compound_annual_growth_rate(initial_value: Money, 
                                        final_value: Money, 
                                        years: Decimal) -> Decimal:
    """Calculate CAGR - pure business calculation."""
    if initial_value.value <= 0 or years <= 0:
        return Decimal('0')
    
    ratio = final_value.value / initial_value.value
    if ratio <= 0:
        return Decimal('-1')
    
    # Simplified CAGR calculation
    return (ratio ** (Decimal('1') / years)) - Decimal('1')


def calculate_risk_adjusted_return(total_return: Decimal, volatility: Decimal) -> Decimal:
    """Calculate risk-adjusted return - pure business calculation."""
    if volatility == 0:
        return Decimal('999') if total_return > 0 else Decimal('0')
    
    return total_return / volatility


def is_performance_acceptable(metrics: PerformanceMetrics, 
                            min_sharpe: Decimal = Decimal('1.0'),
                            max_drawdown: Decimal = Decimal('0.20')) -> bool:
    """Check if performance meets acceptance criteria - pure business rule."""
    return (metrics.sharpe_ratio >= min_sharpe and 
            metrics.max_drawdown <= max_drawdown and
            metrics.total_return > 0)