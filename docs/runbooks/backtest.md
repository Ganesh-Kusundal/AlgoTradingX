# Backtesting Runbook

## Overview
This runbook provides step-by-step instructions for running backtests with the AlgoTrading system.

## Prerequisites
- Python 3.9+
- Virtual environment activated
- Dependencies installed: `pip install -r requirements.txt`
- Market data available in `data/` directory

## Quick Start

### 1. Basic Backtest
```bash
# Run a simple backtest with MA crossover strategy
python -m src.app.backtest_app.main \
    --symbols AXISBANK HDFCBANK ICICIBANK \
    --strategy ma_crossover \
    --start-date 2024-01-01 \
    --end-date 2024-01-31 \
    --initial-capital 100000
```

### 2. Advanced Backtest with Custom Parameters
```bash
python -m src.app.backtest_app.main \
    --symbols RELIANCE TCS INFY \
    --strategy rsi \
    --start-date 2024-01-01 \
    --end-date 2024-01-31 \
    --initial-capital 500000 \
    --rsi-period 21 \
    --oversold-level 25 \
    --overbought-level 75
```

## Configuration Options

### Strategy Selection
- `ma_crossover`: Moving Average Crossover
- `rsi`: RSI-based strategy
- `mean_reversion`: Mean reversion strategy

### Common Parameters
- `--symbols`: List of stock symbols (e.g., AXISBANK HDFCBANK)
- `--start-date`: Start date in YYYY-MM-DD format
- `--end-date`: End date in YYYY-MM-DD format
- `--initial-capital`: Starting capital amount (default: 100000)
- `--config-file`: Path to custom configuration file

### Strategy-Specific Parameters

#### MA Crossover
- `--short-window`: Short MA period (default: 20)
- `--long-window`: Long MA period (default: 50)

#### RSI Strategy
- `--rsi-period`: RSI calculation period (default: 14)
- `--oversold-level`: Oversold threshold (default: 30)
- `--overbought-level`: Overbought threshold (default: 70)

#### Mean Reversion
- `--lookback-period`: Lookback period for mean calculation (default: 20)
- `--zscore-threshold`: Z-score entry threshold (default: 2.0)

## Output Analysis

### Console Output
The backtest will display:
- Strategy name and parameters
- Symbols being traded
- Trade-by-trade results
- Final performance metrics

### Generated Files
- `backtest_results_YYYYMMDD_HHMMSS.json`: Detailed results
- `performance_report.html`: Visual performance report
- `trades_log.csv`: Individual trade records

### Performance Metrics
- **Total Return**: Percentage return on investment
- **Sharpe Ratio**: Risk-adjusted returns
- **Max Drawdown**: Largest peak-to-trough decline
- **Win Rate**: Percentage of profitable trades
- **Total Trades**: Number of trades executed

## Troubleshooting

### Common Issues

#### 1. No Data Found
```bash
Error: No market data found for symbol XYZ
Solution: Check if XYZ data exists in data/ directory
```

#### 2. Insufficient Data Points
```bash
Error: Not enough data points for strategy calculation
Solution: Use longer date range or symbols with sufficient history
```

#### 3. Strategy Parameters Invalid
```bash
Error: Invalid parameter combination
Solution: Check parameter ranges and compatibility
```

### Performance Issues

#### Slow Backtest Execution
1. Reduce number of symbols
2. Shorten date range
3. Use partitioned data if available
4. Check system resources (memory, CPU)

#### High Memory Usage
1. Process symbols in batches
2. Use data streaming for large datasets
3. Monitor memory usage with system tools

## Best Practices

### Strategy Development
1. Start with simple strategies (MA crossover)
2. Test on small datasets first
3. Validate strategy logic manually
4. Use walk-forward analysis for robustness

### Risk Management
1. Always set realistic position sizes
2. Use stop-loss orders
3. Diversify across multiple symbols
4. Monitor maximum drawdown limits

### Data Quality
1. Verify data completeness
2. Check for outliers and data errors
3. Use multiple data sources when possible
4. Regularly update market data

## Examples

### Example 1: MA Crossover Backtest
```bash
python -m src.app.backtest_app.main \
    --symbols AXISBANK HDFCBANK \
    --strategy ma_crossover \
    --start-date 2024-01-01 \
    --end-date 2024-01-31 \
    --initial-capital 100000 \
    --short-window 10 \
    --long-window 30
```

### Example 2: RSI Strategy with Custom Parameters
```bash
python -m src.app.backtest_app.main \
    --symbols RELIANCE TCS \
    --strategy rsi \
    --start-date 2024-01-01 \
    --end-date 2024-01-31 \
    --rsi-period 21 \
    --oversold-level 25 \
    --overbought-level 75
```

### Example 3: Comprehensive Analysis
```bash
# Run multiple strategies for comparison
for strategy in ma_crossover rsi mean_reversion; do
    python -m src.app.backtest_app.main \
        --symbols AXISBANK HDFCBANK ICICIBANK \
        --strategy $strategy \
        --start-date 2024-01-01 \
        --end-date 2024-01-31
done
```

## Support

For issues:
1. Check the troubleshooting section above
2. Review logs for detailed error messages
3. Check data availability and quality
4. Verify configuration parameters

For feature requests or bug reports, please create an issue in the repository.
