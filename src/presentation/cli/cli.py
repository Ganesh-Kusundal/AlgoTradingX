#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
import json
import click
import logging
from typing import List

# Configure basic logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


@click.group()
def cli():
    """AlgoTrading CLI"""
    pass


@cli.command()
@click.option('--symbols', '-s', multiple=True, help='Symbols to include (repeatable)')
@click.option('--start', required=True, help='Start date YYYY-MM-DD')
@click.option('--end', required=True, help='End date YYYY-MM-DD')
@click.option('--strategy', type=click.Choice(['mac'], case_sensitive=False), default='mac')
@click.option('--short-window', type=int, default=50, show_default=True)
@click.option('--long-window', type=int, default=200, show_default=True)
def backtest(symbols: List[str], start: str, end: str, strategy: str, short_window: int, long_window: int):
    """Run a backtest on real DuckDB data."""
    try:
        from src.application.services.event_driven_backtester import EventDrivenBacktester
        from src.domain.services.trading.strategy_integration import MovingAverageCrossoverIntegrator

        if not symbols:
            # Default to a small representative set
            symbols = ['RELIANCE', 'TCS', 'HDFCBANK']

        logger.info(f"Running backtest: strategy={strategy}, symbols={list(symbols)}, {start}..{end}")
        integrator = MovingAverageCrossoverIntegrator(
            symbol_list=list(symbols)
        )
        engine = EventDrivenBacktester()  # Uses DatabaseManager
        results = engine.run_backtest(start, end)

        stats = integrator.get_strategy_stats()
        integrator.close()

        # Use presentation adapter for output formatting - separation of concerns
        from src.adapters.presentation.cli_presenter import CLIPresenter
        presenter = CLIPresenter()
        
        # Business data - no formatting
        business_results = {
            'period': {'start': start, 'end': end},
            'symbols': list(symbols),
            'strategy': {'name': 'MovingAverageCrossover', 'short': short_window, 'long': long_window},
            'engine': results,
            'strategy_stats': stats,
        }
        
        # Let presentation adapter handle ALL formatting concerns
        formatted_output = presenter.format_backtest_results_cli(business_results)
        click.echo(formatted_output)
        sys.exit(0)
    except Exception as e:
        logger.error(f"Backtest failed: {e}")
        sys.exit(1)


@cli.command()
@click.option('--symbol', '-s', required=True, help='Symbol to optimize')
@click.option('--start', required=True, help='Start date YYYY-MM-DD')
@click.option('--end', required=True, help='End date YYYY-MM-DD')
@click.option('--short-range', default='10,20,50', help='Comma-separated short MA candidates')
@click.option('--long-range', default='100,150,200', help='Comma-separated long MA candidates')
def optimize(symbol: str, start: str, end: str, short_range: str, long_range: str):
    """Simple grid-search optimizer for MA crossover windows."""
    try:
        from src.application.services.event_driven_backtester import EventDrivenBacktester
        from src.domain.services.trading.strategy_integration import MovingAverageCrossoverIntegrator

        shorts = [int(x) for x in short_range.split(',') if x.strip()]
        longs = [int(x) for x in long_range.split(',') if x.strip()]
        candidates = [(s, l) for s in shorts for l in longs if s < l]

        best = None
        results_list = []
        for sw, lw in candidates:
            integrator = MovingAverageCrossoverIntegrator([symbol])
            engine = EventDrivenBacktester()  # Uses DatabaseManager
            engine.run_backtest(start, end)
            stats = integrator.get_strategy_stats()
            score = stats.get('signals_generated', 0)  # Proxy score (replace with PnL when available)
            results_list.append({'short': sw, 'long': lw, 'score': score})
            if (best is None) or (score > best['score']):
                best = {'short': sw, 'long': lw, 'score': score}
            integrator.close()

        # Use presentation adapter for output formatting - separation of concerns
        from src.adapters.presentation.cli_presenter import CLIPresenter
        presenter = CLIPresenter()
        
        # Business data - no formatting
        optimization_results = {'symbol': symbol, 'period': {'start': start, 'end': end}, 'best': best, 'trials': results_list}
        
        # Let presentation adapter handle ALL formatting concerns
        formatted_output = presenter.format_optimization_results_cli(optimization_results)
        click.echo(formatted_output)
        sys.exit(0)
    except Exception as e:
        logger.error(f"Optimize failed: {e}")
        sys.exit(1)


@cli.command()
@click.option('--symbols', '-s', multiple=True, help='Symbols to analyze (optional)')
def analyze(symbols: List[str]):
    """Analyze database and show basic stats for symbols."""
    try:
        # Use DuckDB directly for analysis
        import duckdb
        
        conn = duckdb.connect("trading.db")
        
        # Get real stats from DuckDB
        total = conn.execute("SELECT COUNT(*) FROM market_data").fetchone()[0]
        uniq = conn.execute("SELECT COUNT(DISTINCT symbol) FROM market_data").fetchone()[0]
        
        # Get latest date
        latest_result = conn.execute("SELECT MAX(timestamp) FROM market_data").fetchone()[0]
        latest = latest_result.strftime('%Y-%m-%d') if latest_result else "No data"
        
        # Get all available symbols
        all_symbols_result = conn.execute("SELECT DISTINCT symbol FROM market_data ORDER BY symbol").fetchall()
        all_symbols = [row[0] for row in all_symbols_result]

        details = []
        if symbols:
            for s in symbols:
                if s in all_symbols:
                    # Get sample data for this symbol
                    count_result = conn.execute("SELECT COUNT(*) FROM market_data WHERE symbol = ?", [s]).fetchone()[0]
                    latest_result = conn.execute("SELECT MAX(timestamp) FROM market_data WHERE symbol = ?", [s]).fetchone()[0]
                    last_date = latest_result.strftime('%Y-%m-%d') if latest_result else "No data"
                    details.append({'symbol': s, 'rows': count_result, 'latest': last_date})
                else:
                    details.append({'symbol': s, 'rows': 0, 'latest': 'Symbol not found'})
        
        conn.close()
        # Use presentation adapter for output formatting - separation of concerns
        from src.adapters.presentation.cli_presenter import CLIPresenter
        presenter = CLIPresenter()
        
        # Business data - no formatting
        analysis_results = {'records': total, 'symbols': uniq, 'latest_date': latest, 'details': details}
        
        # Let presentation adapter handle ALL formatting concerns
        formatted_output = presenter.format_analysis_results_cli(analysis_results)
        click.echo(formatted_output)
        sys.exit(0)
    except Exception as e:
        logger.error(f"Analyze failed: {e}")
        sys.exit(1)


@cli.command()
@click.option('--streamlit', is_flag=True, default=False)
def dashboard(streamlit: bool):
    """Launch dashboard."""
    try:
        if streamlit:
            import subprocess
            subprocess.run(['streamlit', 'run', 'src/dashboard.py'], check=False)
        else:
            from src.dashboard import run_dashboard
            run_dashboard()
        sys.exit(0)
    except Exception as e:
        logger.error(f"Dashboard failed: {e}")
        sys.exit(1)


# Import and add data command group
from src.presentation.cli.commands.data_commands import data
cli.add_command(data)


if __name__ == '__main__':
    cli()
