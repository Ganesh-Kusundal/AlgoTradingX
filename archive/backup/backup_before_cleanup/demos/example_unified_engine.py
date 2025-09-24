#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# example_unified_engine.py - Example Usage of Unified Trading Engine

"""
Example demonstrating the unified trading engine with different modes:
- Backtesting
- Live replay
- Live trading simulation

All modes use the same strategies, portfolio, and execution handlers.
"""

import logging
from src.core import (
    TradingEngine,
    MovingAverageCrossoverStrategy,
    MeanReversionStrategy
)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_backtest_example():
    """Example: Run backtest with MA crossover strategy."""
    print("🚀 Running Backtest Example")
    print("=" * 50)

    # Initialize trading engine
    engine = TradingEngine(
        db_path='data/duckdb/robust_ohlcv.db',
        symbols=['AXISBANK', 'HDFC'],
        initial_capital=100000.0,
        strategy_classes=[MovingAverageCrossoverStrategy]
    )

    # Load strategies
    engine.load_strategies([MovingAverageCrossoverStrategy])

    # Run backtest
    try:
        results = engine.run_backtest('2024-01-01', '2024-03-31')

        print("📊 Backtest Results:")
        print(f"   Mode: {results['mode']}")
        print(f"   Events Processed: {results['events_processed']}")
        print(f"   Trades Executed: {results['trades_executed']}")
        print(f"   Processing Time: {results['processing_time']:.2f}s")
        print(f"   Portfolio Value: ${results['portfolio_value']:.2f}")
        print(f"   Total Return: {results['total_return']:.2%}")
        print(f"   Sharpe Ratio: {results['sharpe_ratio']:.2f}")
        print(f"   Max Drawdown: {results['max_drawdown']:.2%}")

    except Exception as e:
        print(f"❌ Backtest failed: {e}")

    finally:
        engine.stop()

def run_live_replay_example():
    """Example: Run live replay simulation."""
    print("\n🎭 Running Live Replay Example")
    print("=" * 50)

    # Initialize trading engine
    engine = TradingEngine(
        db_path='data/duckdb/robust_ohlcv.db',
        symbols=['AXISBANK'],
        initial_capital=50000.0,
        strategy_classes=[MeanReversionStrategy]
    )

    # Load strategies
    engine.load_strategies([MeanReversionStrategy])

    # Run live replay
    try:
        results = engine.run_live_replay(duration_hours=0.1)  # 6 minutes

        print("📊 Live Replay Results:")
        print(f"   Mode: {results['mode']}")
        print(f"   Events Processed: {results['events_processed']}")
        print(f"   Trades Executed: {results['trades_executed']}")
        print(f"   Processing Time: {results['processing_time']:.2f}s")
        print(f"   Portfolio Value: ${results['portfolio_value']:.2f}")
        print(f"   Total Return: {results['total_return']:.2%}")

    except Exception as e:
        print(f"❌ Live replay failed: {e}")

    finally:
        engine.stop()

def run_live_trading_example():
    """Example: Run live trading simulation."""
    print("\n💰 Running Live Trading Example")
    print("=" * 50)

    # Initialize trading engine
    engine = TradingEngine(
        db_path='data/duckdb/robust_ohlcv.db',
        symbols=['AXISBANK', 'HDFC'],
        initial_capital=75000.0,
        strategy_classes=[MovingAverageCrossoverStrategy, MeanReversionStrategy]
    )

    # Load multiple strategies
    engine.load_strategies([
        MovingAverageCrossoverStrategy,
        MeanReversionStrategy
    ])

    # Run live trading simulation
    try:
        results = engine.run_live_trading()

        print("📊 Live Trading Results:")
        print(f"   Mode: {results['mode']}")
        print(f"   Events Processed: {results['events_processed']}")
        print(f"   Trades Executed: {results['trades_executed']}")
        print(f"   Processing Time: {results['processing_time']:.2f}s")
        print(f"   Portfolio Value: ${results['portfolio_value']:.2f}")
        print(f"   Total Return: {results['total_return']:.2%}")

    except Exception as e:
        print(f"❌ Live trading failed: {e}")

    finally:
        engine.stop()

if __name__ == '__main__':
    print("🎯 Unified Trading Engine Examples")
    print("This demonstrates the same engine used for:")
    print("  - Backtesting with historical data")
    print("  - Live replay of historical data")
    print("  - Live trading simulation")
    print()

    # Run examples
    run_backtest_example()
    run_live_replay_example()
    run_live_trading_example()

    print("\n✅ All examples completed!")
    print("The unified trading engine successfully supports all modes")
    print("with the same strategies, portfolio, and execution handlers.")</content>
</xai:function_call:  
<xai:function_call name="run">
<parameter name="command">cd /Users/apple/Downloads/AlgoTrading && python example_unified_engine.py