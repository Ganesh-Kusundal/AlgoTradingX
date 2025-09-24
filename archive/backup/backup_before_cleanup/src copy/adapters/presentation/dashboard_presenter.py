#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dashboard Presenter Adapter

This module handles ALL dashboard presentation concerns.
NO business logic - only web UI formatting and data preparation.

SEPARATION OF CONCERNS:
- This adapter handles ALL web presentation formatting
- Business logic has NO knowledge of web UI requirements
- HTML, CSS, JavaScript data preparation handled here
"""

import json
from typing import Dict, Any, List, Optional
from datetime import datetime
from decimal import Decimal

from src.domain.entities.portfolio.portfolio import Portfolio
from src.domain.services.portfolio.performance_analyzer import PerformanceMetrics


class DashboardPresenter:
    """
    Dashboard presentation adapter.
    
    Contains ALL web UI presentation concerns:
    - Chart data preparation
    - Table formatting for web display
    - JSON API response formatting
    - HTML template data preparation
    - CSS class assignment based on values
    """
    
    def __init__(self):
        """Initialize dashboard presenter."""
        pass
    
    def format_portfolio_summary_for_web(self, portfolio: Portfolio) -> Dict[str, Any]:
        """
        Format portfolio summary for web display - presentation concern only.
        
        Args:
            portfolio: Portfolio domain entity
            
        Returns:
            Dictionary formatted for web display
        """
        try:
            # Web formatting - presentation concern
            summary = {
                'cash_balance': {
                    'value': float(portfolio.cash_balance.value),
                    'formatted': self._format_currency_for_web(portfolio.cash_balance),
                    'css_class': 'positive' if portfolio.cash_balance.value > 0 else 'zero'
                },
                'total_positions': len([p for p in portfolio.positions.values() if p.side.value != 'FLAT']),
                'symbols': list(portfolio.get_symbols()),
                'is_profitable': portfolio.is_profitable(),
                'last_updated': datetime.now().isoformat()
            }
            
            # Add total value if available
            try:
                total_value = portfolio.get_total_value()
                summary['total_value'] = {
                    'value': float(total_value.value),
                    'formatted': self._format_currency_for_web(total_value),
                    'css_class': self._get_value_css_class(total_value.value)
                }
            except Exception:
                summary['total_value'] = None
            
            return summary
            
        except Exception as e:
            return {'error': f'Failed to format portfolio summary: {str(e)}'}
    
    def format_positions_for_table(self, positions: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Format positions for web table display - presentation concern only.
        
        Args:
            positions: Dictionary of positions from domain
            
        Returns:
            List of dictionaries formatted for web table
        """
        try:
            formatted_positions = []
            
            for symbol, position in positions.items():
                if position.side.value == 'FLAT':
                    continue  # Skip flat positions
                
                # Web table formatting - presentation concern
                formatted_position = {
                    'symbol': symbol,
                    'side': position.side.value,
                    'quantity': {
                        'value': position.quantity.value,
                        'formatted': f"{position.quantity.value:,}",
                        'css_class': 'quantity'
                    },
                    'average_cost': {
                        'value': float(position.average_cost.value),
                        'formatted': self._format_currency_for_web(position.average_cost),
                        'css_class': 'price'
                    },
                    'market_price': {
                        'value': float(position.market_price.value),
                        'formatted': self._format_currency_for_web(position.market_price),
                        'css_class': 'price'
                    },
                    'market_value': {
                        'value': float(position.market_value().value),
                        'formatted': self._format_currency_for_web(position.market_value()),
                        'css_class': self._get_value_css_class(position.market_value().value)
                    },
                    'unrealized_pnl': {
                        'value': float(position.unrealized_pnl().value),
                        'formatted': self._format_currency_for_web(position.unrealized_pnl()),
                        'css_class': self._get_pnl_css_class(position.unrealized_pnl().value)
                    },
                    'is_profitable': position.is_profitable()
                }
                
                formatted_positions.append(formatted_position)
            
            return formatted_positions
            
        except Exception as e:
            return [{'error': f'Failed to format positions: {str(e)}'}]
    
    def format_performance_metrics_for_cards(self, metrics: PerformanceMetrics) -> List[Dict[str, Any]]:
        """
        Format performance metrics for dashboard cards - presentation concern only.
        
        Args:
            metrics: Performance metrics from domain
            
        Returns:
            List of card data for web display
        """
        try:
            cards = []
            
            # Total Return Card
            if hasattr(metrics, 'total_return'):
                cards.append({
                    'title': 'Total Return',
                    'value': {
                        'raw': float(metrics.total_return),
                        'formatted': self._format_percentage_for_web(metrics.total_return),
                        'css_class': self._get_pnl_css_class(metrics.total_return)
                    },
                    'icon': 'trending-up' if metrics.total_return > 0 else 'trending-down',
                    'color': 'success' if metrics.total_return > 0 else 'danger'
                })
            
            # Sharpe Ratio Card
            if hasattr(metrics, 'sharpe_ratio'):
                cards.append({
                    'title': 'Sharpe Ratio',
                    'value': {
                        'raw': float(metrics.sharpe_ratio),
                        'formatted': f"{float(metrics.sharpe_ratio):.3f}",
                        'css_class': self._get_sharpe_css_class(metrics.sharpe_ratio)
                    },
                    'icon': 'bar-chart',
                    'color': self._get_sharpe_color(metrics.sharpe_ratio)
                })
            
            # Max Drawdown Card
            if hasattr(metrics, 'max_drawdown'):
                cards.append({
                    'title': 'Max Drawdown',
                    'value': {
                        'raw': float(metrics.max_drawdown),
                        'formatted': self._format_percentage_for_web(metrics.max_drawdown),
                        'css_class': 'negative'
                    },
                    'icon': 'trending-down',
                    'color': 'warning'
                })
            
            # Win Rate Card
            if hasattr(metrics, 'win_rate'):
                cards.append({
                    'title': 'Win Rate',
                    'value': {
                        'raw': float(metrics.win_rate),
                        'formatted': self._format_percentage_for_web(metrics.win_rate),
                        'css_class': self._get_win_rate_css_class(metrics.win_rate)
                    },
                    'icon': 'target',
                    'color': self._get_win_rate_color(metrics.win_rate)
                })
            
            # Total Trades Card
            if hasattr(metrics, 'total_trades'):
                cards.append({
                    'title': 'Total Trades',
                    'value': {
                        'raw': metrics.total_trades,
                        'formatted': f"{metrics.total_trades:,}",
                        'css_class': 'neutral'
                    },
                    'icon': 'activity',
                    'color': 'info'
                })
            
            return cards
            
        except Exception as e:
            return [{'title': 'Error', 'value': {'formatted': str(e), 'css_class': 'error'}}]
    
    def format_chart_data_for_equity_curve(self, equity_history: List[tuple]) -> Dict[str, Any]:
        """
        Format equity curve data for chart display - presentation concern only.
        
        Args:
            equity_history: List of (timestamp, value) tuples
            
        Returns:
            Chart data formatted for web display
        """
        try:
            if not equity_history:
                return {'labels': [], 'datasets': []}
            
            # Chart formatting - presentation concern
            labels = []
            values = []
            
            for timestamp, value in equity_history:
                # Format timestamp for chart labels
                if isinstance(timestamp, datetime):
                    labels.append(timestamp.strftime('%Y-%m-%d'))
                else:
                    labels.append(str(timestamp))
                
                # Format value for chart
                if hasattr(value, 'value'):
                    values.append(float(value.value))
                else:
                    values.append(float(value))
            
            # Chart.js format - presentation concern
            chart_data = {
                'labels': labels,
                'datasets': [{
                    'label': 'Portfolio Value',
                    'data': values,
                    'borderColor': '#2196F3',
                    'backgroundColor': 'rgba(33, 150, 243, 0.1)',
                    'borderWidth': 2,
                    'fill': True,
                    'tension': 0.1
                }]
            }
            
            return chart_data
            
        except Exception as e:
            return {
                'labels': ['Error'],
                'datasets': [{
                    'label': 'Error',
                    'data': [0],
                    'borderColor': '#f44336'
                }]
            }
    
    def format_api_response(self, data: Any, success: bool = True, 
                          message: Optional[str] = None) -> Dict[str, Any]:
        """
        Format API response for web frontend - presentation concern only.
        
        Args:
            data: Data to include in response
            success: Whether the operation was successful
            message: Optional message
            
        Returns:
            Formatted API response
        """
        response = {
            'success': success,
            'timestamp': datetime.now().isoformat(),
            'data': self._make_json_serializable(data) if data is not None else None
        }
        
        if message:
            response['message'] = message
        
        return response
    
    def _format_currency_for_web(self, value: Any) -> str:
        """Format currency for web display - presentation formatting."""
        try:
            if hasattr(value, 'value'):
                numeric_value = float(value.value)
            else:
                numeric_value = float(value)
            
            return f"${numeric_value:,.2f}"
        except (ValueError, TypeError):
            return "$0.00"
    
    def _format_percentage_for_web(self, value: Any) -> str:
        """Format percentage for web display - presentation formatting."""
        try:
            if hasattr(value, 'value'):
                numeric_value = float(value.value)
            else:
                numeric_value = float(value)
            
            return f"{numeric_value * 100:.2f}%"
        except (ValueError, TypeError):
            return "0.00%"
    
    def _get_value_css_class(self, value: Any) -> str:
        """Get CSS class based on value - presentation styling."""
        try:
            numeric_value = float(value) if not hasattr(value, 'value') else float(value.value)
            
            if numeric_value > 0:
                return 'positive'
            elif numeric_value < 0:
                return 'negative'
            else:
                return 'zero'
        except (ValueError, TypeError):
            return 'neutral'
    
    def _get_pnl_css_class(self, value: Any) -> str:
        """Get CSS class for P&L values - presentation styling."""
        try:
            numeric_value = float(value) if not hasattr(value, 'value') else float(value.value)
            
            if numeric_value > 0:
                return 'profit'
            elif numeric_value < 0:
                return 'loss'
            else:
                return 'breakeven'
        except (ValueError, TypeError):
            return 'neutral'
    
    def _get_sharpe_css_class(self, sharpe_ratio: Any) -> str:
        """Get CSS class for Sharpe ratio - presentation styling."""
        try:
            ratio = float(sharpe_ratio) if not hasattr(sharpe_ratio, 'value') else float(sharpe_ratio.value)
            
            if ratio > 1.0:
                return 'excellent'
            elif ratio > 0.5:
                return 'good'
            elif ratio > 0:
                return 'fair'
            else:
                return 'poor'
        except (ValueError, TypeError):
            return 'neutral'
    
    def _get_sharpe_color(self, sharpe_ratio: Any) -> str:
        """Get color for Sharpe ratio - presentation styling."""
        try:
            ratio = float(sharpe_ratio) if not hasattr(sharpe_ratio, 'value') else float(sharpe_ratio.value)
            
            if ratio > 1.0:
                return 'success'
            elif ratio > 0.5:
                return 'info'
            elif ratio > 0:
                return 'warning'
            else:
                return 'danger'
        except (ValueError, TypeError):
            return 'secondary'
    
    def _get_win_rate_css_class(self, win_rate: Any) -> str:
        """Get CSS class for win rate - presentation styling."""
        try:
            rate = float(win_rate) if not hasattr(win_rate, 'value') else float(win_rate.value)
            
            if rate > 0.6:
                return 'high-win-rate'
            elif rate > 0.4:
                return 'medium-win-rate'
            else:
                return 'low-win-rate'
        except (ValueError, TypeError):
            return 'neutral'
    
    def _get_win_rate_color(self, win_rate: Any) -> str:
        """Get color for win rate - presentation styling."""
        try:
            rate = float(win_rate) if not hasattr(win_rate, 'value') else float(win_rate.value)
            
            if rate > 0.6:
                return 'success'
            elif rate > 0.4:
                return 'info'
            else:
                return 'warning'
        except (ValueError, TypeError):
            return 'secondary'
    
    def _make_json_serializable(self, obj: Any) -> Any:
        """Make object JSON serializable - presentation concern."""
        if hasattr(obj, '__dict__'):
            return {k: self._make_json_serializable(v) for k, v in obj.__dict__.items() if not k.startswith('_')}
        elif isinstance(obj, dict):
            return {k: self._make_json_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, (list, tuple)):
            return [self._make_json_serializable(item) for item in obj]
        elif isinstance(obj, Decimal):
            return float(obj)
        elif isinstance(obj, datetime):
            return obj.isoformat()
        elif hasattr(obj, 'value'):
            return self._make_json_serializable(obj.value)
        else:
            return obj