#!/usr/bin/python
# -*- coding: utf-8 -*-
# cli.py

import click
import json
import sys
from pathlib import Path
from src.core.backtest import Backtest
from src.strategies.ma_crossover import MovingAverageCrossoverStrategy
from src.strategies.mean_reversion import MeanReversionStrategy
from src.dashboard import run_dashboard  # Assuming dashboard.py exists

@click.group()
def cli():
    """
    CLI for Algo Trading System: Backtest, Optimize, and Visualize strategies.
    """
    pass

@cli.command()
@click.option('--strategy', required=True, help='Strategy name (e.g., "ma-crossover", "mean-reversion").')
@click.option('--params', required=True, help='JSON string of strategy parameters (e.g., \'{"short_window": 100, "long_window": 400}\').')
@click.option('--data-dir', required=True, help='Path to data directory containing CSV files.')
@click.option('--initial-capital', default=100000.0, type=float, help='Initial capital for backtest.')
@click.option('--heartbeat', default=0.0, type=float, help='Heartbeat interval in seconds (0 for historical).')
@click.option('--start-date', default='2000-01-01', help='Start date for backtest.')
def backtest(strategy, params, data_dir, initial_capital, heartbeat, start_date):
    """
    Run a backtest for the specified strategy.
    """
    try:
        params_dict = json.loads(params)
    except json.JSONDecodeError:
        click.echo("Error: Invalid JSON in --params. Use single quotes around JSON string.")
        sys.exit(1)

    # Map strategy name to class
    strategy_map = {
        'ma-crossover': MovingAverageCrossoverStrategy,
        'mean-reversion': MeanReversionStrategy,
    }
    if strategy not in strategy_map:
        click.echo(f"Error: Unknown strategy '{strategy}'. Available: {list(strategy_map.keys())}")
        sys.exit(1)

    # Validate data directory
    data_path = Path(data_dir)
    if not data_path.exists():
        click.echo(f"Error: Data directory '{data_dir}' does not exist.")
        sys.exit(1)

    # Parse start date
    from datetime import datetime
    start_dt = datetime.strptime(start_date, '%Y-%m-%d')

    # Instantiate and run backtest
    bt = Backtest(
        csv_dir=str(data_path),
        symbol_list=['AAPL'],  # Default symbols; can be extended
        initial_capital=initial_capital,
        heartbeat=heartbeat,
        start_date=start_dt,
        data_handler_cls=None,  # Use default HistoricCSVDataHandler
        execution_handler_cls=None,  # Use default SimulatedExecutionHandler
        portfolio_cls=None,  # Use default Portfolio
        strategy_cls=strategy_map[strategy],
        strategy_params_dict=params_dict
    )
    bt.simulate_trading()
    click.echo("Backtest completed. Check 'equity.csv' for results.")

@cli.command()
@click.option('--strategy', required=True, help='Strategy name (e.g., "mean-reversion").')
@click.option('--param-grid', required=True, help='JSON string of parameter grid (e.g., \'{"ols_window": [50,100], "z_high": [2,3]}\').')
@click.option('--data-dir', required=True, help='Path to data directory.')
@click.option('--output', default='./output', help='Output directory for optimization results.')
def optimize(strategy, param_grid, data_dir, output):
    """
    Optimize strategy parameters using grid search.
    """
    try:
        param_grid_dict = json.loads(param_grid)
    except json.JSONDecodeError:
        click.echo("Error: Invalid JSON in --param-grid.")
        sys.exit(1)

    # Strategy class mapping (same as backtest)
    strategy_map = {
        'mean-reversion': MeanReversionStrategy,
        # Add more as developed
    }
    if strategy not in strategy_map:
        click.echo(f"Error: Unknown strategy '{strategy}' for optimization.")
        sys.exit(1)

    # Simple grid search (extend with sklearn GridSearchCV for CV)
    from itertools import product
    param_values = list(product(*param_grid_dict.values()))
    param_names = list(param_grid_dict.keys())
    results = []

    output_path = Path(output)
    output_path.mkdir(exist_ok=True)

    for params in param_values:
        param_dict = dict(zip(param_names, params))
        click.echo(f"Optimizing with params: {param_dict}")

        # Run backtest (simplified; in practice, integrate with full Backtest class)
        # Placeholder: Assume a function run_strategy_backtest(params) returns metrics
        metrics = run_strategy_backtest(param_dict, data_dir)  # Define this function
        results.append({'params': param_dict, 'metrics': metrics})

    # Save results
    results_df = pd.DataFrame(results)
    results_df.to_csv(output_path / 'optimization_results.csv', index=False)
    click.echo(f"Optimization complete. Results saved to {output}/optimization_results.csv")

def run_strategy_backtest(param_dict, data_dir):
    # Placeholder implementation; replace with actual Backtest simulation
    # This would instantiate Backtest and run simulate_trading()
    return {'sharpe': 1.2, 'total_return': 15.0, 'max_dd': 5.0}  # Dummy metrics

@cli.command()
@click.option('--backtest-file', required=True, help='Path to equity.csv from backtest.')
@click.option('--port', default=8501, type=int, help='Port for Streamlit dashboard.')
def dashboard(backtest_file, port):
    """
    Launch Streamlit dashboard for backtest visualization.
    """
    if not Path(backtest_file).exists():
        click.echo(f"Error: Backtest file '{backtest_file}' not found.")
        sys.exit(1)

    run_dashboard(backtest_file, port=port)
    click.echo(f"Dashboard launched at http://localhost:{port}")

if __name__ == '__main__':
    cli()