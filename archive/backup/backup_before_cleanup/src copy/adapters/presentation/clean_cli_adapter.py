#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Clean CLI Adapter

This module handles ALL CLI concerns without mixing business logic.
NO business logic - only command parsing and presentation coordination.

SEPARATION OF CONCERNS:
- This adapter handles ALL CLI concerns (argument parsing, command routing)
- Business logic is delegated to use cases and services
- Presentation is delegated to presentation adapters
"""

import sys
from typing import List, Dict, Any, Optional
from datetime import datetime

try:
    import click
    HAS_CLICK = True
except ImportError:
    HAS_CLICK = False

from src.adapters.presentation.cli_presenter import CLIPresenter
from src.adapters.presentation.backtest_presenter import BacktestPresenter


class CleanCLIAdapter:
    """
    Clean CLI adapter that separates command-line concerns.
    
    Contains ALL CLI concerns:
    - Command parsing and validation
    - Help text and documentation
    - Error handling for CLI
    - Coordination between business logic and presentation
    """
    
    def __init__(self):
        """Initialize CLI adapter."""
        self.cli_presenter = CLIPresenter()
        self.backtest_presenter = BacktestPresenter()
    
    def create_cli_application(self):
        """Create CLI application with separated concerns."""
        if not HAS_CLICK:
            self.cli_presenter.print_error("Click library not available. Please install with: pip install click")
            return None
        
        @click.group()
        def cli():
            """AlgoTrading CLI - Clean Architecture Implementation"""
            pass
        
        @cli.command()
        @click.option('--symbols', '-s', multiple=True, 
                     help='Symbols to backtest (can be used multiple times)')
        @click.option('--start', required=True, 
                     help='Start date in YYYY-MM-DD format')
        @click.option('--end', required=True, 
                     help='End date in YYYY-MM-DD format')
        @click.option('--strategy', default='ma_crossover',
                     help='Strategy to use (default: ma_crossover)')
        @click.option('--capital', type=float, default=100000.0,
                     help='Initial capital (default: 100000)')
        @click.option('--output', type=click.Choice(['cli', 'json', 'html']), 
                     default='cli', help='Output format')
        def backtest(symbols: List[str], start: str, end: str, strategy: str, 
                    capital: float, output: str):
            """Run a backtest with clean architecture separation."""
            try:
                # CLI concern - input validation and parsing
                if not symbols:
                    symbols = ['AAPL', 'GOOGL', 'MSFT']  # Default symbols
                    self.cli_presenter.print_info(f"No symbols specified, using defaults: {list(symbols)}")
                
                # CLI concern - validate date format
                try:
                    datetime.strptime(start, '%Y-%m-%d')
                    datetime.strptime(end, '%Y-%m-%d')
                except ValueError:
                    self.cli_presenter.print_error("Invalid date format. Use YYYY-MM-DD")
                    sys.exit(1)
                
                # CLI concern - show progress
                self.cli_presenter.print_info(f"Starting backtest: {list(symbols)} from {start} to {end}")
                
                # Delegate to business logic (use case)
                results = self._execute_backtest_use_case(
                    symbols=list(symbols),
                    start_date=start,
                    end_date=end,
                    strategy_name=strategy,
                    initial_capital=capital
                )
                
                # Delegate to presentation layer
                self._present_backtest_results(results, output)
                
            except Exception as e:
                self.cli_presenter.print_error(f"Backtest failed: {str(e)}")
                sys.exit(1)
        
        @cli.command()
        @click.option('--symbols', '-s', multiple=True,
                     help='Symbols to analyze (optional)')
        @click.option('--output', type=click.Choice(['cli', 'json']), 
                     default='cli', help='Output format')
        def analyze(symbols: List[str], output: str):
            """Analyze market data with clean architecture separation."""
            try:
                # CLI concern - show progress
                self.cli_presenter.print_info("Analyzing market data...")
                
                # Delegate to business logic (use case)
                analysis_results = self._execute_analysis_use_case(list(symbols) if symbols else None)
                
                # Delegate to presentation layer
                self._present_analysis_results(analysis_results, output)
                
            except Exception as e:
                self.cli_presenter.print_error(f"Analysis failed: {str(e)}")
                sys.exit(1)
        
        @cli.command()
        @click.option('--format', type=click.Choice(['table', 'list']), 
                     default='table', help='Display format')
        def symbols(format: str):
            """List available symbols with clean architecture separation."""
            try:
                # Delegate to business logic (use case)
                available_symbols = self._get_available_symbols_use_case()
                
                # Delegate to presentation layer
                self._present_symbols_list(available_symbols, format)
                
            except Exception as e:
                self.cli_presenter.print_error(f"Failed to get symbols: {str(e)}")
                sys.exit(1)
        
        return cli
    
    def _execute_backtest_use_case(self, symbols: List[str], start_date: str, 
                                  end_date: str, strategy_name: str, 
                                  initial_capital: float) -> Dict[str, Any]:
        """
        Execute backtest use case - delegates to business logic.
        
        This method coordinates with business logic without containing it.
        """
        # This would delegate to a BacktestUseCase in a real implementation
        # For now, return mock results to demonstrate separation
        
        self.cli_presenter.print_info("Executing backtest use case...")
        
        # Mock results - in real implementation, this would come from use case
        mock_results = {
            'symbols': symbols,
            'start_date': start_date,
            'end_date': end_date,
            'strategy': strategy_name,
            'initial_capital': initial_capital,
            'performance_metrics': type('MockMetrics', (), {
                'total_return': 0.15,
                'annualized_return': 0.12,
                'sharpe_ratio': 1.2,
                'max_drawdown': 0.08,
                'win_rate': 0.65,
                'total_trades': 45
            })(),
            'risk_metrics': type('MockRisk', (), {
                'leverage': 1.2,
                'concentration': 0.25,
                'var_daily': type('MockMoney', (), {'value': 2500})()
            })(),
            'final_portfolio': type('MockPortfolio', (), {
                'cash_balance': type('MockMoney', (), {'value': 85000})(),
                'get_total_value': lambda: type('MockMoney', (), {'value': 115000})()
            })()
        }
        
        return mock_results
    
    def _execute_analysis_use_case(self, symbols: Optional[List[str]]) -> Dict[str, Any]:
        """
        Execute analysis use case - delegates to business logic.
        
        This method coordinates with business logic without containing it.
        """
        # This would delegate to an AnalysisUseCase in a real implementation
        
        self.cli_presenter.print_info("Executing analysis use case...")
        
        # Mock results - in real implementation, this would come from use case
        mock_results = {
            'total_records': 1500000,
            'unique_symbols': 372,
            'date_range': {
                'start': '2023-01-01',
                'end': '2024-12-31'
            },
            'symbols_analyzed': symbols or ['All symbols']
        }
        
        return mock_results
    
    def _get_available_symbols_use_case(self) -> List[str]:
        """
        Get available symbols use case - delegates to business logic.
        
        This method coordinates with business logic without containing it.
        """
        # This would delegate to a GetSymbolsUseCase in a real implementation
        
        self.cli_presenter.print_info("Getting available symbols...")
        
        # Mock symbols - in real implementation, this would come from use case
        return ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA', 'META', 'NVDA', 'NFLX']
    
    def _present_backtest_results(self, results: Dict[str, Any], output_format: str) -> None:
        """
        Present backtest results - delegates to presentation layer.
        
        This method coordinates presentation without containing formatting logic.
        """
        if output_format == 'cli':
            # Delegate to CLI presenter
            self.cli_presenter.print_backtest_summary(results)
            
        elif output_format == 'json':
            # Delegate to JSON presenter
            json_output = self.backtest_presenter.format_backtest_results_json(results)
            print(json_output)
            
        elif output_format == 'html':
            # Delegate to HTML presenter
            html_output = self.backtest_presenter.create_html_report(results)
            
            # Save HTML file - CLI concern
            filename = f"backtest_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            try:
                with open(filename, 'w') as f:
                    f.write(html_output)
                self.cli_presenter.print_success(f"HTML report saved to: {filename}")
            except Exception as e:
                self.cli_presenter.print_error(f"Failed to save HTML report: {str(e)}")
    
    def _present_analysis_results(self, results: Dict[str, Any], output_format: str) -> None:
        """
        Present analysis results - delegates to presentation layer.
        
        This method coordinates presentation without containing formatting logic.
        """
        if output_format == 'cli':
            # Delegate to CLI presenter
            self.cli_presenter.print_market_data_summary(results)
            
        elif output_format == 'json':
            # Delegate to JSON formatting
            import json
            print(json.dumps(results, indent=2, default=str))
    
    def _present_symbols_list(self, symbols: List[str], format_type: str) -> None:
        """
        Present symbols list - delegates to presentation layer.
        
        This method coordinates presentation without containing formatting logic.
        """
        if format_type == 'table':
            # Delegate to CLI presenter for table format
            headers = ['Symbol']
            rows = [[symbol] for symbol in symbols]
            self.cli_presenter.print_table(headers, rows, "Available Symbols")
            
        elif format_type == 'list':
            # Delegate to CLI presenter for list format
            self.cli_presenter.print_symbol_list(symbols)
    
    def run_cli(self, args: Optional[List[str]] = None) -> None:
        """
        Run CLI application - CLI concern only.
        
        Args:
            args: Optional command line arguments (for testing)
        """
        cli_app = self.create_cli_application()
        
        if cli_app is None:
            sys.exit(1)
        
        try:
            if args:
                # For testing - CLI concern
                cli_app(args)
            else:
                # Normal execution - CLI concern
                cli_app()
        except SystemExit:
            # Expected for CLI applications
            pass
        except Exception as e:
            self.cli_presenter.print_error(f"CLI application error: {str(e)}")
            sys.exit(1)


def create_clean_cli() -> CleanCLIAdapter:
    """
    Factory function to create clean CLI adapter.
    
    Returns:
        CleanCLIAdapter instance
    """
    return CleanCLIAdapter()


def main():
    """Main entry point for clean CLI."""
    cli_adapter = create_clean_cli()
    cli_adapter.run_cli()


if __name__ == "__main__":
    main()