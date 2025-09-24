#!/usr/bin/python
# -*- coding: utf-8 -*-
# backtest.py - Event-driven backtester for DuckDB data (SQLite removed)

from __future__ import print_function
import sys
from pathlib import Path
try:
    import Queue as queue
except ImportError:
    import queue
import logging
from typing import Optional, List
import duckdb

# Add project root to sys.path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.portfolio import Portfolio

logger = logging.getLogger(__name__)

class Backtest(object):
    """
    Enscapsulates the settings and components for carrying out
    an event-driven backtest using DuckDB data from Parquet files.
    """
    def __init__(self, db_path: str = 'data/duckdb/ohlcv.db', symbol_list: Optional[List[str]] = None, 
                 initial_capital: float = 100000.0, strategy_cls=None, data_handler=None):
        """
        Initialises the backtest.

        Parameters:
        db_path - Path to DuckDB database with minute prices.
        symbol_list - List of symbols to backtest.
        initial_capital - Starting capital for the portfolio.
        strategy_cls - The strategy class to use.
        data_handler - Optional data handler (DuckDB-based).
        """
        self.db_path = db_path
        self.symbol_list = symbol_list or ['AXISBANK']
        self.initial_capital = initial_capital
        self.strategy_cls = strategy_cls
        self.data_handler = data_handler
        
        # Components
        self.events = queue.Queue()
        self.portfolio = None  # Will init later
        self.strategy = None
        
        logger.info(f"Backtest initialized with DuckDB at {db_path}")

    def _init_components(self):
        """Initialize strategy and portfolio."""
        if self.strategy_cls:
            self.strategy = self.strategy_cls(self.data_handler)
        self.portfolio = Portfolio(self.initial_capital, self.data_handler)

    def get_data(self, symbol: str, start_date: str, end_date: str):
        """Fetch data from DuckDB for backtest period."""
        conn = duckdb.connect(self.db_path)
        query = f"""
            SELECT * FROM ohlcv 
            WHERE symbol = '{symbol}' 
            AND DATE(timestamp) BETWEEN '{start_date}' AND '{end_date}'
            ORDER BY timestamp
        """
        df = conn.execute(query).df()
        conn.close()
        return df

    def simulate_trading(self, start_date: str = '2025-01-01', end_date: str = '2025-09-12'):
        """
        Runs the backtest simulation.
        """
        self._init_components()
        
        for symbol in self.symbol_list:
            df = self.get_data(symbol, start_date, end_date)
            if df.empty:
                logger.warning(f"No data for {symbol}")
                continue
            
            # Simulate events: for each bar
            for idx, row in df.iterrows():
                # Market event
                self.events.put(('MARKET', symbol, row['timestamp'], row))
                
                # Strategy generates signal
                if self.strategy:
                    signal = self.strategy.calculate_signals(row)
                    if signal:
                        self.events.put(('SIGNAL', signal))
                
                # Execution (simulated fill)
                while not self.events.empty():
                    event = self.events.get()
                    if event[0] == 'SIGNAL':
                        # Execute order
                        price = row['close']
                        shares = 100  # Fixed size
                        self.portfolio.update_position(symbol, shares, price)
                        logger.info(f"Executed: {shares} {symbol} at {price}")
        
        # Final metrics
        metrics = self.portfolio.calculate_metrics()
        logger.info(f"Backtest complete. Total Return: {metrics.get('total_return', 0):.2%}")