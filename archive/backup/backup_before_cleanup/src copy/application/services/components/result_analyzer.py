#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Result analyzer component responsible for calculating and analyzing backtest results."""

from typing import Dict, Any, List
import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)

class ResultAnalyzer:
    """
    Analyzes backtest results and calculates performance metrics.
    Handles performance calculation, risk metrics, and result storage.
    """
    def __init__(self, initial_capital: float):
        """
        Initialize the result analyzer.
        
        Args:
            initial_capital: Starting capital for the backtest
        """
        self.initial_capital = initial_capital
        self.returns = None
        self.equity_curve = None
        
    def calculate_returns(self, positions_df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate returns from positions history.
        
        Args:
            positions_df: DataFrame with position values over time
            
        Returns:
            DataFrame with calculated returns
        """
        try:
            self.returns = positions_df['total'].pct_change()
            self.equity_curve = (1.0 + self.returns).cumprod()
            return self.returns
        except Exception as e:
            logger.error(f"Failed to calculate returns: {str(e)}")
            raise

    def calculate_metrics(self) -> Dict[str, Any]:
        """
        Calculate key performance metrics.
        
        Returns:
            Dictionary containing calculated metrics
        """
        if self.returns is None:
            raise ValueError("Returns have not been calculated yet")
            
        try:
            metrics = {}
            
            # Basic metrics
            metrics['total_return'] = (self.equity_curve[-1] if len(self.equity_curve) > 0 else 1.0) - 1.0
            metrics['sharpe_ratio'] = self._calculate_sharpe_ratio()
            metrics['max_drawdown'] = self._calculate_max_drawdown()
            
            # Additional metrics
            metrics['volatility'] = self.returns.std() * np.sqrt(252)  # Annualized
            metrics['win_rate'] = len(self.returns[self.returns > 0]) / len(self.returns)
            
            # Risk metrics
            metrics['var_95'] = self._calculate_var(0.95)
            metrics['var_99'] = self._calculate_var(0.99)
            
            logger.info(f"Calculated metrics: Sharpe={metrics['sharpe_ratio']:.2f}, Return={metrics['total_return']:.2%}")
            return metrics
        except Exception as e:
            logger.error(f"Failed to calculate metrics: {str(e)}")
            raise

    def _calculate_sharpe_ratio(self) -> float:
        """Calculate annualized Sharpe ratio."""
        if self.returns is None or len(self.returns) == 0:
            return 0.0
        return np.sqrt(252) * self.returns.mean() / self.returns.std()

    def _calculate_max_drawdown(self) -> float:
        """Calculate maximum drawdown percentage."""
        if self.equity_curve is None or len(self.equity_curve) == 0:
            return 0.0
        rolling_max = self.equity_curve.expanding().max()
        drawdowns = self.equity_curve / rolling_max - 1.0
        return drawdowns.min()

    def _calculate_var(self, confidence: float) -> float:
        """Calculate Value at Risk at given confidence level."""
        if self.returns is None or len(self.returns) == 0:
            return 0.0
        return np.percentile(self.returns, (1 - confidence) * 100)

    def generate_tearsheet(self, positions_df: pd.DataFrame, trades_list: List[Dict]) -> Dict[str, Any]:
        """
        Generate comprehensive performance tearsheet.
        
        Args:
            positions_df: DataFrame with position values
            trades_list: List of executed trades
            
        Returns:
            Dictionary with tearsheet data
        """
        try:
            # Calculate base metrics
            self.calculate_returns(positions_df)
            metrics = self.calculate_metrics()
            
            # Add trade analysis
            metrics['trade_analysis'] = self._analyze_trades(trades_list)
            
            # Add drawdown periods
            metrics['drawdown_periods'] = self._analyze_drawdowns()
            
            # Add monthly returns
            metrics['monthly_returns'] = self._calculate_monthly_returns()
            
            return metrics
        except Exception as e:
            logger.error(f"Failed to generate tearsheet: {str(e)}")
            raise

    def _analyze_trades(self, trades_list: List[Dict]) -> Dict[str, Any]:
        """Analyze individual trades statistics."""
        if not trades_list:
            return {}
            
        profits = [t['profit'] for t in trades_list]
        return {
            'total_trades': len(trades_list),
            'profitable_trades': len([p for p in profits if p > 0]),
            'avg_profit': np.mean(profits),
            'largest_profit': max(profits),
            'largest_loss': min(profits)
        }

    def _analyze_drawdowns(self) -> List[Dict[str, Any]]:
        """Analyze drawdown periods."""
        if self.equity_curve is None:
            return []
            
        drawdown_periods = []
        rolling_max = self.equity_curve.expanding().max()
        drawdowns = self.equity_curve / rolling_max - 1.0
        
        # Find drawdown periods
        in_drawdown = False
        start_idx = None
        
        for idx, value in drawdowns.items():
            if not in_drawdown and value < 0:
                in_drawdown = True
                start_idx = idx
            elif in_drawdown and value >= 0:
                in_drawdown = False
                drawdown_periods.append({
                    'start': start_idx,
                    'end': idx,
                    'depth': drawdowns[start_idx:idx].min()
                })
                
        return drawdown_periods

    def _calculate_monthly_returns(self) -> pd.Series:
        """Calculate monthly return statistics."""
        if self.returns is None:
            return pd.Series()
            
        monthly = self.returns.resample('M').agg(lambda x: (1 + x).prod() - 1)
        return monthly