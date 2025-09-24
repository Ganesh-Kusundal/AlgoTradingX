#!/usr/bin/python
# -*- coding: utf-8 -*-
# simple_ma.py - Simple Moving Average Strategy for backtesting

from __future__ import print_function

import numpy as np
from src.domain.services.trading.strategy import Strategy
from src.domain.value_objects.execution.event import SignalEvent, MarketEvent

class SimpleMAStrategy(Strategy):
    """
    Simple Moving Average Crossover Strategy.
    Generates LONG/EXIT signals when short MA crosses above/below long MA.
    """
    def __init__(self, data_handler, events, short_window=50, long_window=200):
        """
        Initialize the strategy.
        
        Parameters:
        data_handler - The DataHandler object.
        events - The Event Queue object.
        short_window - Lookback for short MA.
        long_window - Lookback for long MA.
        """
        super(SimpleMAStrategy, self).__init__()
        self.data_handler = data_handler
        self.events = events
        self.short_window = short_window
        self.long_window = long_window
        # Track position state per symbol dynamically
        self.bought = {}
        self.bars = data_handler.bars  # Assume partitioned DF available

    def calculate_signals(self, event):
        """
        Calculate signals for each symbol using latest bars.
        """
        if not isinstance(event, MarketEvent):
            return
        
        symbol = event.symbol
        if symbol not in self.bought:
            self.bought[symbol] = False
        bar_date = event.timestamp
        # Filter bars for symbol if multi-symbol
        symbol_bars = self.bars[self.bars['symbol'] == symbol].copy()
        if len(symbol_bars) < self.long_window:
            return
        
        symbol_bars = symbol_bars.sort_values('timestamp')
        closes = symbol_bars['close'].values
        short_ma = np.mean(closes[-self.short_window:])
        long_ma = np.mean(closes[-self.long_window:])
        
        if short_ma > long_ma and not self.bought[symbol]:
            # strategy_id=1, signal_type='LONG', strength=1.0
            signal = SignalEvent(1, symbol, bar_date, 'LONG', 1.0)
            self.events.put(signal)
            self.bought[symbol] = True
            print(f"Signal: LONG {symbol} at {bar_date}")
        elif short_ma < long_ma and self.bought[symbol]:
            signal = SignalEvent(1, symbol, bar_date, 'EXIT', 1.0)
            self.events.put(signal)
            self.bought[symbol] = False
            print(f"Signal: EXIT {symbol} at {bar_date}")