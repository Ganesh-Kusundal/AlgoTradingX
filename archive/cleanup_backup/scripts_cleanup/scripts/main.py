#!/usr/bin/python
# -*- coding: utf-8 -*-
# main.py - Main runner for Algo Trading System (DuckDB only)

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from core.backtest import Backtest
from strategies.simple_ma import SimpleMAStrategy

if __name__ == '__main__':
    # Run backtest with SimpleMA strategy on AXISBANK using DuckDB
    bt = Backtest(db_path='data/duckdb/ohlcv.db', symbol_list=['AXISBANK'], strategy_cls=SimpleMAStrategy)
    bt.simulate_trading()