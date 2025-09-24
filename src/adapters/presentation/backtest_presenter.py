#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Backtest Presenter Adapter

This module handles ALL presentation concerns for backtest results.
NO business logic - only data formatting and presentation.

SEPARATION OF CONCERNS:
- This adapter handles ALL presentation formatting
- Business logic has NO knowledge of output formats
- JSON, HTML, CLI formatting handled here, not in business logic
"""

import json
from typing import Dict, Any, List
from datetime import datetime
from decimal import Decimal

from src.domain.entities.portfolio.portfolio import Portfolio
from src.domain.services.portfolio.performance_analyzer import PerformanceMetrics
from src.domain.services.risk.risk_calculator import RiskMetrics


class BacktestPresenter:
    """
    Backtest presentation adapter.
    
    Contains ALL presentation formatting concerns:
    - JSON serialization
    - CLI output formatting
    - HTML report generation
    - Data visualization preparation
    - Number formatting and rounding
    """
    
    def __init__(self, decimal_places: int = 4):
        """
        Initialize backtest presenter.
        
        Args:
            decimal_places: Number of decimal places for formatting
        """
        self.decimal_places = decimal_places
    
    def format_backtest_results_json(self, results: Dict[str, Any]) -> str:
        """
        Format backtest results as JSON - presentation concern only.
        
        Args:
            results: Raw backtest results from business logic
            
        Returns:
            Formatted JSON string
        """
        try:
            # Convert business objects to presentation format
            formatted_results = self._convert_to_serializable(results)
            
            # Add presentation metadata
            formatted_results['formatted_at'] = datetime.now().isoformat()
            formatted_results['format_version'] = '1.0'
            
            # JSON serialization - presentation concern
            return json.dumps(formatted_results, indent=2, default=self._json_serializer)
            
        except Exception as e:
            return json.dumps({'error': f'Failed to format results: {str(e)}'}, indent=2)
    
    def format_backtest_results_cli(self, results: Dict[str, Any]) -> str:
        """
        Format backtest results for CLI output - presentation concern only.
        
        Args:
            results: Raw backtest results from business logic
            
        Returns:
            Formatted CLI string
        """
        try:
            # CLI formatting - presentation concern
            output_lines = []
            output_lines.append("=" * 60)
            output_lines.append("BACKTEST RESULTS")
            output_lines.append("=" * 60)
            
            # Format basic metrics - presentation formatting
            if 'performance_metrics' in results:
                metrics = results['performance_metrics']
                output_lines.append("\nPERFORMANCE METRICS:")
                output_lines.append("-" * 30)
                
                if hasattr(metrics, 'total_return'):
                    output_lines.append(f"Total Return:      {self._format_percentage(metrics.total_return)}")
                if hasattr(metrics, 'annualized_return'):
                    output_lines.append(f"Annualized Return: {self._format_percentage(metrics.annualized_return)}")
                if hasattr(metrics, 'sharpe_ratio'):
                    output_lines.append(f"Sharpe Ratio:      {self._format_decimal(metrics.sharpe_ratio)}")
                if hasattr(metrics, 'max_drawdown'):
                    output_lines.append(f"Max Drawdown:      {self._format_percentage(metrics.max_drawdown)}")
                if hasattr(metrics, 'win_rate'):
                    output_lines.append(f"Win Rate:          {self._format_percentage(metrics.win_rate)}")
                if hasattr(metrics, 'total_trades'):
                    output_lines.append(f"Total Trades:      {metrics.total_trades}")
            
            # Format risk metrics - presentation formatting
            if 'risk_metrics' in results:
                risk = results['risk_metrics']
                output_lines.append("\nRISK METRICS:")
                output_lines.append("-" * 30)
                
                if hasattr(risk, 'leverage'):
                    output_lines.append(f"Leverage:          {self._format_decimal(risk.leverage)}")
                if hasattr(risk, 'concentration'):
                    output_lines.append(f"Concentration:     {self._format_percentage(risk.concentration)}")
                if hasattr(risk, 'var_daily'):
                    output_lines.append(f"Daily VaR:         {self._format_money(risk.var_daily)}")
            
            # Format portfolio summary - presentation formatting
            if 'final_portfolio' in results:
                portfolio = results['final_portfolio']
                output_lines.append("\nFINAL PORTFOLIO:")
                output_lines.append("-" * 30)
                
                if hasattr(portfolio, 'cash_balance'):
                    output_lines.append(f"Cash Balance:      {self._format_money(portfolio.cash_balance)}")
                if hasattr(portfolio, 'positions'):
                    output_lines.append(f"Active Positions:  {len([p for p in portfolio.positions.values() if p.side.value != 'FLAT'])}")
                
                total_value = portfolio.get_total_value() if hasattr(portfolio, 'get_total_value') else None
                if total_value:
                    output_lines.append(f"Total Value:       {self._format_money(total_value)}")
            
            output_lines.append("=" * 60)
            
            return "\n".join(output_lines)
            
        except Exception as e:
            return f"Error formatting CLI output: {str(e)}"
    
    def format_backtest_summary(self, results: Dict[str, Any]) -> Dict[str, str]:
        """
        Format backtest summary for display - presentation concern only.
        
        Args:
            results: Raw backtest results from business logic
            
        Returns:
            Dictionary with formatted summary values
        """
        try:
            summary = {}
            
            # Extract and format key metrics - presentation formatting
            if 'performance_metrics' in results:
                metrics = results['performance_metrics']
                
                if hasattr(metrics, 'total_return'):
                    summary['Total Return'] = self._format_percentage(metrics.total_return)
                if hasattr(metrics, 'sharpe_ratio'):
                    summary['Sharpe Ratio'] = self._format_decimal(metrics.sharpe_ratio)
                if hasattr(metrics, 'max_drawdown'):
                    summary['Max Drawdown'] = self._format_percentage(metrics.max_drawdown)
                if hasattr(metrics, 'total_trades'):
                    summary['Total Trades'] = str(metrics.total_trades)
            
            if 'final_portfolio' in results:
                portfolio = results['final_portfolio']
                total_value = portfolio.get_total_value() if hasattr(portfolio, 'get_total_value') else None
                if total_value:
                    summary['Final Value'] = self._format_money(total_value)
            
            return summary
            
        except Exception as e:
            return {'Error': f'Failed to format summary: {str(e)}'}
    
    def format_trades_table(self, trades: List[Any]) -> List[Dict[str, str]]:
        """
        Format trades for table display - presentation concern only.
        
        Args:
            trades: List of trade domain objects
            
        Returns:
            List of dictionaries with formatted trade data
        """
        try:
            formatted_trades = []
            
            for trade in trades:
                formatted_trade = {
                    'Symbol': trade.symbol.value if hasattr(trade.symbol, 'value') else str(trade.symbol),
                    'Side': trade.side.value if hasattr(trade.side, 'value') else str(trade.side),
                    'Quantity': str(trade.quantity.value) if hasattr(trade.quantity, 'value') else str(trade.quantity),
                    'Price': self._format_money(trade.price) if hasattr(trade, 'price') else 'N/A',
                    'Total': self._format_money(trade.total_cost()) if hasattr(trade, 'total_cost') else 'N/A'
                }
                formatted_trades.append(formatted_trade)
            
            return formatted_trades
            
        except Exception as e:
            return [{'Error': f'Failed to format trades: {str(e)}'}]
    
    def _convert_to_serializable(self, obj: Any) -> Any:
        """Convert business objects to JSON-serializable format - presentation concern."""
        if hasattr(obj, '__dict__'):
            # Convert object to dictionary
            result = {}
            for key, value in obj.__dict__.items():
                if not key.startswith('_'):  # Skip private attributes
                    result[key] = self._convert_to_serializable(value)
            return result
        elif isinstance(obj, dict):
            return {key: self._convert_to_serializable(value) for key, value in obj.items()}
        elif isinstance(obj, (list, tuple)):
            return [self._convert_to_serializable(item) for item in obj]
        elif isinstance(obj, Decimal):
            return float(obj)
        elif hasattr(obj, 'value'):
            # Handle value objects
            return self._convert_to_serializable(obj.value)
        else:
            return obj
    
    def _json_serializer(self, obj: Any) -> Any:
        """Custom JSON serializer for business objects - presentation concern."""
        if isinstance(obj, datetime):
            return obj.isoformat()
        elif isinstance(obj, Decimal):
            return float(obj)
        elif hasattr(obj, 'value'):
            return obj.value
        elif hasattr(obj, '__dict__'):
            return {k: v for k, v in obj.__dict__.items() if not k.startswith('_')}
        else:
            return str(obj)
    
    def _format_percentage(self, value: Any) -> str:
        """Format value as percentage - presentation formatting."""
        try:
            if hasattr(value, 'value'):
                numeric_value = float(value.value)
            else:
                numeric_value = float(value)
            
            return f"{numeric_value * 100:.{self.decimal_places}f}%"
        except (ValueError, TypeError):
            return "N/A"
    
    def _format_decimal(self, value: Any) -> str:
        """Format decimal value - presentation formatting."""
        try:
            if hasattr(value, 'value'):
                numeric_value = float(value.value)
            else:
                numeric_value = float(value)
            
            return f"{numeric_value:.{self.decimal_places}f}"
        except (ValueError, TypeError):
            return "N/A"
    
    def _format_money(self, value: Any) -> str:
        """Format money value - presentation formatting."""
        try:
            if hasattr(value, 'value'):
                numeric_value = float(value.value)
            else:
                numeric_value = float(value)
            
            # Format with currency symbol and thousands separator
            return f"${numeric_value:,.{self.decimal_places}f}"
        except (ValueError, TypeError):
            return "N/A"
    
    def create_html_report(self, results: Dict[str, Any]) -> str:
        """
        Create HTML report from backtest results - presentation concern only.
        
        Args:
            results: Raw backtest results from business logic
            
        Returns:
            HTML report string
        """
        try:
            # HTML template - presentation concern
            html_template = """
            <!DOCTYPE html>
            <html>
            <head>
                <title>Backtest Report</title>
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 20px; }}
                    .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
                    .metrics {{ display: flex; flex-wrap: wrap; gap: 20px; margin: 20px 0; }}
                    .metric-card {{ background-color: #f9f9f9; padding: 15px; border-radius: 5px; min-width: 200px; }}
                    .metric-value {{ font-size: 24px; font-weight: bold; color: #2196F3; }}
                    .metric-label {{ font-size: 14px; color: #666; }}
                    table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
                    th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                    th {{ background-color: #f2f2f2; }}
                </style>
            </head>
            <body>
                <div class="header">
                    <h1>Backtest Report</h1>
                    <p>Generated on: {timestamp}</p>
                </div>
                
                <div class="metrics">
                    {metrics_cards}
                </div>
                
                <h2>Detailed Results</h2>
                {detailed_results}
            </body>
            </html>
            """
            
            # Generate metrics cards - presentation formatting
            metrics_cards = ""
            if 'performance_metrics' in results:
                metrics = results['performance_metrics']
                
                if hasattr(metrics, 'total_return'):
                    metrics_cards += f"""
                    <div class="metric-card">
                        <div class="metric-value">{self._format_percentage(metrics.total_return)}</div>
                        <div class="metric-label">Total Return</div>
                    </div>
                    """
                
                if hasattr(metrics, 'sharpe_ratio'):
                    metrics_cards += f"""
                    <div class="metric-card">
                        <div class="metric-value">{self._format_decimal(metrics.sharpe_ratio)}</div>
                        <div class="metric-label">Sharpe Ratio</div>
                    </div>
                    """
            
            # Generate detailed results - presentation formatting
            detailed_results = "<pre>" + self.format_backtest_results_cli(results) + "</pre>"
            
            # Fill template - presentation concern
            return html_template.format(
                timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                metrics_cards=metrics_cards,
                detailed_results=detailed_results
            )
            
        except Exception as e:
            return f"<html><body><h1>Error generating HTML report</h1><p>{str(e)}</p></body></html>"