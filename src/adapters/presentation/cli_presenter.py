#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CLI Presenter Adapter

This module handles ALL CLI presentation concerns.
NO business logic - only command-line formatting and output.

SEPARATION OF CONCERNS:
- This adapter handles ALL CLI formatting
- Business logic has NO knowledge of CLI output
- Colors, tables, progress bars handled here, not in business logic
"""

import sys
from typing import Dict, Any, List, Optional
from datetime import datetime
from decimal import Decimal

try:
    import click
    HAS_CLICK = True
except ImportError:
    HAS_CLICK = False


class CLIPresenter:
    """
    CLI presentation adapter.
    
    Contains ALL CLI presentation concerns:
    - Colored output formatting
    - Table formatting
    - Progress indicators
    - Error message formatting
    - Success/failure indicators
    """
    
    def __init__(self, use_colors: bool = True):
        """
        Initialize CLI presenter.
        
        Args:
            use_colors: Whether to use colored output
        """
        self.use_colors = use_colors and HAS_CLICK
    
    def print_success(self, message: str) -> None:
        """Print success message - presentation concern only."""
        if self.use_colors:
            click.echo(click.style(f"✅ {message}", fg='green'))
        else:
            print(f"SUCCESS: {message}")
    
    def print_error(self, message: str) -> None:
        """Print error message - presentation concern only."""
        if self.use_colors:
            click.echo(click.style(f"❌ {message}", fg='red'), err=True)
        else:
            print(f"ERROR: {message}", file=sys.stderr)
    
    def print_warning(self, message: str) -> None:
        """Print warning message - presentation concern only."""
        if self.use_colors:
            click.echo(click.style(f"⚠️  {message}", fg='yellow'))
        else:
            print(f"WARNING: {message}")
    
    def print_info(self, message: str) -> None:
        """Print info message - presentation concern only."""
        if self.use_colors:
            click.echo(click.style(f"ℹ️  {message}", fg='blue'))
        else:
            print(f"INFO: {message}")
    
    def print_header(self, title: str, width: int = 60) -> None:
        """Print formatted header - presentation concern only."""
        separator = "=" * width
        
        if self.use_colors:
            click.echo(click.style(separator, fg='cyan'))
            click.echo(click.style(title.center(width), fg='cyan', bold=True))
            click.echo(click.style(separator, fg='cyan'))
        else:
            print(separator)
            print(title.center(width))
            print(separator)
    
    def print_section(self, title: str, width: int = 40) -> None:
        """Print section header - presentation concern only."""
        separator = "-" * width
        
        if self.use_colors:
            click.echo(f"\n{click.style(title, fg='yellow', bold=True)}")
            click.echo(click.style(separator, fg='yellow'))
        else:
            print(f"\n{title}")
            print(separator)
    
    def print_table(self, headers: List[str], rows: List[List[str]], 
                   title: Optional[str] = None) -> None:
        """Print formatted table - presentation concern only."""
        if not rows:
            self.print_warning("No data to display")
            return
        
        # Calculate column widths - presentation formatting
        col_widths = [len(header) for header in headers]
        for row in rows:
            for i, cell in enumerate(row):
                if i < len(col_widths):
                    col_widths[i] = max(col_widths[i], len(str(cell)))
        
        # Print title if provided
        if title:
            self.print_section(title)
        
        # Print table - presentation formatting
        self._print_table_row(headers, col_widths, is_header=True)
        self._print_table_separator(col_widths)
        
        for row in rows:
            self._print_table_row(row, col_widths)
    
    def _print_table_row(self, row: List[str], col_widths: List[int], 
                         is_header: bool = False) -> None:
        """Print single table row - presentation formatting."""
        formatted_cells = []
        for i, cell in enumerate(row):
            if i < len(col_widths):
                formatted_cell = str(cell).ljust(col_widths[i])
                formatted_cells.append(formatted_cell)
        
        row_text = " | ".join(formatted_cells)
        
        if self.use_colors and is_header:
            click.echo(click.style(f"| {row_text} |", fg='cyan', bold=True))
        else:
            print(f"| {row_text} |")
    
    def _print_table_separator(self, col_widths: List[int]) -> None:
        """Print table separator - presentation formatting."""
        separator_parts = ["-" * width for width in col_widths]
        separator = "-+-".join(separator_parts)
        print(f"+-{separator}-+")
    
    def print_key_value_pairs(self, data: Dict[str, Any], title: Optional[str] = None) -> None:
        """Print key-value pairs - presentation concern only."""
        if title:
            self.print_section(title)
        
        # Find maximum key length for alignment - presentation formatting
        max_key_length = max(len(str(key)) for key in data.keys()) if data else 0
        
        for key, value in data.items():
            formatted_key = str(key).ljust(max_key_length)
            formatted_value = self._format_value_for_display(value)
            
            if self.use_colors:
                click.echo(f"{click.style(formatted_key, fg='green')}: {formatted_value}")
            else:
                print(f"{formatted_key}: {formatted_value}")
    
    def print_progress_bar(self, current: int, total: int, description: str = "") -> None:
        """Print progress bar - presentation concern only."""
        if not HAS_CLICK:
            # Fallback for environments without click
            percentage = (current / total) * 100 if total > 0 else 0
            print(f"{description} {current}/{total} ({percentage:.1f}%)")
            return
        
        # Use click's progress bar
        bar_length = 40
        filled_length = int(bar_length * current / total) if total > 0 else 0
        bar = "█" * filled_length + "░" * (bar_length - filled_length)
        percentage = (current / total) * 100 if total > 0 else 0
        
        progress_text = f"{description} |{bar}| {current}/{total} ({percentage:.1f}%)"
        
        if self.use_colors:
            click.echo(f"\r{click.style(progress_text, fg='blue')}", nl=False)
        else:
            print(f"\r{progress_text}", end="", flush=True)
    
    def print_backtest_summary(self, results: Dict[str, Any]) -> None:
        """Print backtest summary - presentation concern only."""
        self.print_header("BACKTEST RESULTS")
        
        # Extract and format key metrics - presentation formatting
        summary_data = {}
        
        if 'performance_metrics' in results:
            metrics = results['performance_metrics']
            
            if hasattr(metrics, 'total_return'):
                summary_data['Total Return'] = self._format_percentage(metrics.total_return)
            if hasattr(metrics, 'annualized_return'):
                summary_data['Annualized Return'] = self._format_percentage(metrics.annualized_return)
            if hasattr(metrics, 'sharpe_ratio'):
                summary_data['Sharpe Ratio'] = self._format_decimal(metrics.sharpe_ratio)
            if hasattr(metrics, 'max_drawdown'):
                summary_data['Max Drawdown'] = self._format_percentage(metrics.max_drawdown)
            if hasattr(metrics, 'win_rate'):
                summary_data['Win Rate'] = self._format_percentage(metrics.win_rate)
            if hasattr(metrics, 'total_trades'):
                summary_data['Total Trades'] = str(metrics.total_trades)
        
        if 'risk_metrics' in results:
            risk = results['risk_metrics']
            
            if hasattr(risk, 'leverage'):
                summary_data['Leverage'] = self._format_decimal(risk.leverage)
            if hasattr(risk, 'concentration'):
                summary_data['Concentration'] = self._format_percentage(risk.concentration)
        
        if 'final_portfolio' in results:
            portfolio = results['final_portfolio']
            
            if hasattr(portfolio, 'cash_balance'):
                summary_data['Final Cash'] = self._format_money(portfolio.cash_balance)
            
            total_value = portfolio.get_total_value() if hasattr(portfolio, 'get_total_value') else None
            if total_value:
                summary_data['Total Value'] = self._format_money(total_value)
        
        # Print summary
        self.print_key_value_pairs(summary_data, "Performance Summary")
    
    def print_symbol_list(self, symbols: List[str], title: str = "Available Symbols") -> None:
        """Print list of symbols - presentation concern only."""
        self.print_section(title)
        
        # Format symbols in columns - presentation formatting
        columns = 4
        for i in range(0, len(symbols), columns):
            row = symbols[i:i+columns]
            formatted_row = [symbol.ljust(12) for symbol in row]
            print("  ".join(formatted_row))
    
    def print_market_data_summary(self, data: Dict[str, Any]) -> None:
        """Print market data summary - presentation concern only."""
        self.print_header("MARKET DATA SUMMARY")
        
        summary_data = {}
        
        if 'total_records' in data:
            summary_data['Total Records'] = f"{data['total_records']:,}"
        if 'unique_symbols' in data:
            summary_data['Unique Symbols'] = str(data['unique_symbols'])
        if 'date_range' in data:
            date_range = data['date_range']
            if isinstance(date_range, dict):
                summary_data['Date Range'] = f"{date_range.get('start', 'N/A')} to {date_range.get('end', 'N/A')}"
            else:
                summary_data['Date Range'] = str(date_range)
        
        self.print_key_value_pairs(summary_data)
    
    def _format_value_for_display(self, value: Any) -> str:
        """Format value for CLI display - presentation formatting."""
        if isinstance(value, (int, float)):
            if isinstance(value, float) and value < 1:
                return f"{value:.4f}"
            else:
                return f"{value:,}"
        elif hasattr(value, 'value'):
            return self._format_value_for_display(value.value)
        else:
            return str(value)
    
    def _format_percentage(self, value: Any) -> str:
        """Format value as percentage - presentation formatting."""
        try:
            if hasattr(value, 'value'):
                numeric_value = float(value.value)
            else:
                numeric_value = float(value)
            
            formatted = f"{numeric_value * 100:.2f}%"
            
            # Add color coding for positive/negative values
            if self.use_colors:
                if numeric_value > 0:
                    return click.style(formatted, fg='green')
                elif numeric_value < 0:
                    return click.style(formatted, fg='red')
            
            return formatted
        except (ValueError, TypeError):
            return "N/A"
    
    def _format_decimal(self, value: Any) -> str:
        """Format decimal value - presentation formatting."""
        try:
            if hasattr(value, 'value'):
                numeric_value = float(value.value)
            else:
                numeric_value = float(value)
            
            return f"{numeric_value:.4f}"
        except (ValueError, TypeError):
            return "N/A"
    
    def _format_money(self, value: Any) -> str:
        """Format money value - presentation formatting."""
        try:
            if hasattr(value, 'value'):
                numeric_value = float(value.value)
            else:
                numeric_value = float(value)
            
            formatted = f"${numeric_value:,.2f}"
            
            # Add color coding for positive/negative values
            if self.use_colors:
                if numeric_value > 0:
                    return click.style(formatted, fg='green')
                elif numeric_value < 0:
                    return click.style(formatted, fg='red')
            
            return formatted
        except (ValueError, TypeError):
            return "N/A"
    
    def clear_line(self) -> None:
        """Clear current line - presentation utility."""
        if HAS_CLICK:
            click.echo("\r" + " " * 80 + "\r", nl=False)
        else:
            print("\r" + " " * 80 + "\r", end="", flush=True)
    
    def confirm_action(self, message: str) -> bool:
        """Ask user for confirmation - presentation interaction."""
        if HAS_CLICK:
            return click.confirm(message)
        else:
            response = input(f"{message} (y/N): ").lower().strip()
            return response in ['y', 'yes']
    
    def format_backtest_results_cli(self, results: Dict[str, Any]) -> str:
        """Format backtest results for CLI output - presentation concern only."""
        try:
            output_lines = []
            output_lines.append("=" * 60)
            output_lines.append("BACKTEST RESULTS")
            output_lines.append("=" * 60)
            
            # Format period and symbols
            if 'period' in results:
                period = results['period']
                output_lines.append(f"Period: {period.get('start', 'N/A')} to {period.get('end', 'N/A')}")
            
            if 'symbols' in results:
                symbols = results['symbols']
                output_lines.append(f"Symbols: {', '.join(symbols)}")
            
            # Format strategy info
            if 'strategy' in results:
                strategy = results['strategy']
                output_lines.append(f"Strategy: {strategy.get('name', 'N/A')}")
                if 'short' in strategy and 'long' in strategy:
                    output_lines.append(f"Parameters: Short={strategy['short']}, Long={strategy['long']}")
            
            # Format engine results
            if 'engine' in results:
                engine = results['engine']
                output_lines.append("\nEngine Results:")
                output_lines.append("-" * 30)
                for key, value in engine.items():
                    output_lines.append(f"{key}: {self._format_value_for_display(value)}")
            
            # Format strategy stats
            if 'strategy_stats' in results:
                stats = results['strategy_stats']
                output_lines.append("\nStrategy Statistics:")
                output_lines.append("-" * 30)
                for key, value in stats.items():
                    output_lines.append(f"{key}: {self._format_value_for_display(value)}")
            
            output_lines.append("=" * 60)
            return "\n".join(output_lines)
            
        except Exception as e:
            return f"Error formatting backtest results: {str(e)}"
    
    def format_optimization_results_cli(self, results: Dict[str, Any]) -> str:
        """Format optimization results for CLI output - presentation concern only."""
        try:
            output_lines = []
            output_lines.append("=" * 60)
            output_lines.append("OPTIMIZATION RESULTS")
            output_lines.append("=" * 60)
            
            # Format basic info
            if 'symbol' in results:
                output_lines.append(f"Symbol: {results['symbol']}")
            
            if 'period' in results:
                period = results['period']
                output_lines.append(f"Period: {period.get('start', 'N/A')} to {period.get('end', 'N/A')}")
            
            # Format best result
            if 'best' in results and results['best']:
                best = results['best']
                output_lines.append("\nBest Configuration:")
                output_lines.append("-" * 30)
                output_lines.append(f"Short Window: {best.get('short', 'N/A')}")
                output_lines.append(f"Long Window: {best.get('long', 'N/A')}")
                output_lines.append(f"Score: {self._format_value_for_display(best.get('score', 'N/A'))}")
            
            # Format trials summary
            if 'trials' in results:
                trials = results['trials']
                output_lines.append(f"\nTotal Trials: {len(trials)}")
                
                if trials:
                    output_lines.append("\nTop 5 Results:")
                    output_lines.append("-" * 30)
                    
                    # Sort by score and show top 5
                    sorted_trials = sorted(trials, key=lambda x: x.get('score', 0), reverse=True)[:5]
                    for i, trial in enumerate(sorted_trials, 1):
                        score = self._format_value_for_display(trial.get('score', 'N/A'))
                        output_lines.append(f"{i}. Short={trial.get('short', 'N/A')}, Long={trial.get('long', 'N/A')}, Score={score}")
            
            output_lines.append("=" * 60)
            return "\n".join(output_lines)
            
        except Exception as e:
            return f"Error formatting optimization results: {str(e)}"
    
    def format_analysis_results_cli(self, results: Dict[str, Any]) -> str:
        """Format analysis results for CLI output - presentation concern only."""
        try:
            output_lines = []
            output_lines.append("=" * 60)
            output_lines.append("DATABASE ANALYSIS")
            output_lines.append("=" * 60)
            
            # Format summary stats
            if 'records' in results:
                output_lines.append(f"Total Records: {results['records']:,}")
            
            if 'symbols' in results:
                output_lines.append(f"Unique Symbols: {results['symbols']}")
            
            if 'latest_date' in results:
                output_lines.append(f"Latest Date: {results['latest_date']}")
            
            # Format symbol details
            if 'details' in results and results['details']:
                output_lines.append("\nSymbol Details:")
                output_lines.append("-" * 30)
                
                for detail in results['details']:
                    symbol = detail.get('symbol', 'N/A')
                    rows = detail.get('rows', 0)
                    latest = detail.get('latest', 'N/A')
                    output_lines.append(f"{symbol}: {rows:,} records, latest: {latest}")
            
            output_lines.append("=" * 60)
            return "\n".join(output_lines)
            
        except Exception as e:
            return f"Error formatting analysis results: {str(e)}"

    def format_symbols_list(self, data: Dict[str, Any]) -> str:
        """Format symbols list for CLI output - presentation concern only."""
        try:
            output_lines = []
            output_lines.append("=" * 60)
            output_lines.append("AVAILABLE SYMBOLS")
            output_lines.append("=" * 60)

            symbols = data.get('symbols', [])
            total_count = data.get('total_count', len(symbols))
            sort_order = data.get('sort_order', 'name')

            output_lines.append(f"Total Symbols: {total_count}")
            output_lines.append(f"Sort Order: {sort_order}")
            output_lines.append("")

            if symbols:
                # Display in columns
                columns = 4
                for i in range(0, len(symbols), columns):
                    row = symbols[i:i+columns]
                    formatted_row = [symbol.ljust(12) for symbol in row]
                    output_lines.append("  ".join(formatted_row))
            else:
                output_lines.append("No symbols found.")

            output_lines.append("=" * 60)
            return "\n".join(output_lines)

        except Exception as e:
            return f"Error formatting symbols list: {str(e)}"

    def format_dates_list(self, data: Dict[str, Any]) -> str:
        """Format dates list for CLI output - presentation concern only."""
        try:
            output_lines = []
            output_lines.append("=" * 60)
            output_lines.append("AVAILABLE TRADING DATES")
            output_lines.append("=" * 60)

            dates = data.get('dates', [])
            total_count = data.get('total_count', len(dates))
            date_range = data.get('date_range', 'N/A')

            output_lines.append(f"Total Dates: {total_count}")
            output_lines.append(f"Date Range: {date_range}")
            output_lines.append("")

            if dates:
                # Show first and last few dates
                if len(dates) <= 10:
                    for date in dates:
                        output_lines.append(f"  {date}")
                else:
                    # Show first 5 and last 5
                    for date in dates[:5]:
                        output_lines.append(f"  {date}")
                    output_lines.append("  ...")
                    for date in dates[-5:]:
                        output_lines.append(f"  {date}")
            else:
                output_lines.append("No dates found.")

            output_lines.append("=" * 60)
            return "\n".join(output_lines)

        except Exception as e:
            return f"Error formatting dates list: {str(e)}"

    def format_symbol_info(self, data: Dict[str, Any]) -> str:
        """Format symbol information for CLI output - presentation concern only."""
        try:
            output_lines = []
            output_lines.append("=" * 80)
            output_lines.append("SYMBOL INFORMATION")
            output_lines.append("=" * 80)

            symbol_info = data.get('symbol_info', [])
            detailed = data.get('detailed', False)
            total_symbols = data.get('total_symbols', len(symbol_info))

            output_lines.append(f"Total Symbols: {total_symbols}")
            output_lines.append(f"Detailed Mode: {'Yes' if detailed else 'No'}")
            output_lines.append("")

            if symbol_info:
                # Table header
                headers = ["Symbol", "Records", "Last Update", "Days Since", "Status"]
                if detailed:
                    headers.extend(["Avg Volume", "Price Range"])

                output_lines.append(" | ".join(f"{h:<12}" for h in headers))
                output_lines.append("-" * (len(headers) * 14))

                for info in symbol_info:
                    symbol = info.get('symbol', 'N/A')[:12]
                    records = f"{info.get('record_count', 0):,}"[:12]
                    last_update = str(info.get('last_date', 'N/A'))[:12]
                    days_since = str(info.get('days_since_update', 'N/A'))[:12]
                    status = info.get('sync_status', 'unknown')[:12]

                    row = [symbol, records, last_update, days_since, status]

                    if detailed:
                        avg_volume = f"{info.get('avg_volume', 0):,.0f}"[:12] if info.get('avg_volume') else 'N/A'[:12]
                        price_range = str(info.get('price_range', 'N/A'))[:12]
                        row.extend([avg_volume, price_range])

                    output_lines.append(" | ".join(f"{cell:<12}" for cell in row))
            else:
                output_lines.append("No symbol information available.")

            output_lines.append("=" * 80)
            return "\n".join(output_lines)

        except Exception as e:
            return f"Error formatting symbol info: {str(e)}"

    def format_database_stats(self, data: Dict[str, Any]) -> str:
        """Format database statistics for CLI output - presentation concern only."""
        try:
            output_lines = []
            output_lines.append("=" * 80)
            output_lines.append("DATABASE STATISTICS")
            output_lines.append("=" * 80)

            # Basic stats
            output_lines.append(f"Database Path: {data.get('database_path', 'N/A')}")
            output_lines.append(f"Database Size: {data.get('database_size_mb', 0):.2f} MB")
            output_lines.append(f"Total Symbols: {data.get('total_symbols', 0)}")
            output_lines.append(f"Total Dates: {data.get('total_dates', 0)}")
            output_lines.append(f"Estimated Records: {data.get('estimated_total_records', 0):,}")
            output_lines.append(f"Date Range: {data.get('date_range', 'N/A')}")
            output_lines.append("")

            # Sample symbols
            sample_symbols = data.get('sample_symbols', [])
            if sample_symbols:
                output_lines.append("Sample Symbol Statistics:")
                output_lines.append("-" * 50)
                headers = ["Symbol", "Records", "Date Range"]
                output_lines.append(" | ".join(f"{h:<15}" for h in headers))
                output_lines.append("-" * 50)

                for symbol_info in sample_symbols[:10]:  # Show first 10
                    symbol = symbol_info.get('symbol', 'N/A')[:15]
                    records = f"{symbol_info.get('records', 0):,}"[:15]
                    date_range = symbol_info.get('date_range', 'N/A')[:15]
                    output_lines.append(" | ".join([symbol, records, date_range]))

            output_lines.append("=" * 80)
            return "\n".join(output_lines)

        except Exception as e:
            return f"Error formatting database stats: {str(e)}"

    def format_health_check(self, data: Dict[str, Any]) -> str:
        """Format health check results for CLI output - presentation concern only."""
        try:
            output_lines = []
            output_lines.append("=" * 80)
            output_lines.append("DATABASE HEALTH CHECK")
            output_lines.append("=" * 80)

            status = data.get('status', 'unknown')
            overall_status = data.get('overall_status', status)

            # Overall status
            if overall_status == 'healthy':
                status_icon = "✅ HEALTHY"
            else:
                status_icon = "❌ UNHEALTHY"

            output_lines.append(f"Overall Status: {status_icon}")
            output_lines.append("")

            # Detailed checks
            output_lines.append("Health Metrics:")
            output_lines.append("-" * 30)

            for key, value in data.items():
                if key not in ['status', 'overall_status']:
                    formatted_key = key.replace('_', ' ').title()
                    if isinstance(value, bool):
                        value_str = "✅ PASS" if value else "❌ FAIL"
                    else:
                        value_str = str(value)
                    output_lines.append(f"{formatted_key}: {value_str}")

            output_lines.append("=" * 80)
            return "\n".join(output_lines)

        except Exception as e:
            return f"Error formatting health check: {str(e)}"

    def format_sync_status(self, data: Dict[str, Any]) -> str:
        """Format sync status for CLI output - presentation concern only."""
        try:
            output_lines = []
            output_lines.append("=" * 80)
            output_lines.append("SYNCHRONIZATION STATUS")
            output_lines.append("=" * 80)

            sync_info = data.get('sync_info', [])
            cutoff_days = data.get('cutoff_days', 30)

            output_lines.append(f"Stale Threshold: {cutoff_days} days")
            output_lines.append("")

            if sync_info:
                headers = ["Symbol", "Last Update", "Days Since", "Records", "Status"]
                output_lines.append(" | ".join(f"{h:<15}" for h in headers))
                output_lines.append("-" * 80)

                for info in sync_info:
                    symbol = info.get('symbol', 'N/A')[:15]
                    last_update = str(info.get('latest_update', 'N/A'))[:15]
                    days_since = str(info.get('days_since_update', 'N/A'))[:15]
                    records = f"{info.get('records_count', 0):,}"[:15]

                    status = info.get('status', 'unknown')
                    if status == 'current':
                        status_display = "✅ Current"[:15]
                    elif status == 'stale':
                        status_display = "⚠️  Stale"[:15]
                    elif status == 'no_data':
                        status_display = "❌ No Data"[:15]
                    else:
                        status_display = status[:15]

                    row = [symbol, last_update, days_since, records, status_display]
                    output_lines.append(" | ".join(f"{cell:<15}" for cell in row))
            else:
                output_lines.append("No synchronization information available.")

            output_lines.append("=" * 80)
            return "\n".join(output_lines)

        except Exception as e:
            return f"Error formatting sync status: {str(e)}"