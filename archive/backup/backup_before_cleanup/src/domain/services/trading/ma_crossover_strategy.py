#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Simple Moving Average Crossover Strategy for backtesting."""

import numpy as np
import pandas as pd
from typing import Dict, List, Any
from datetime import datetime
from src.domain.services.trading.strategy import Strategy
from src.domain.value_objects.execution.event import SignalEvent

class SimpleMACrossoverStrategy(Strategy):
    """
    Simple Moving Average Crossover Strategy.

    This strategy generates LONG signals when the short-term MA crosses above
    the long-term MA, and EXIT signals when it crosses below.
    """

    def __init__(self, data_handler, events_queue, short_window: int = 20, long_window: int = 50):
        """
        Initialize the strategy.

        Args:
            data_handler: Data handler providing market data
            events_queue: Queue for sending signals
            short_window: Period for short moving average (default: 20)
            long_window: Period for long moving average (default: 50)
        """
        self.data_handler = data_handler
        self.events_queue = events_queue
        self.short_window = short_window
        self.long_window = long_window

        # Track position state per symbol
        self.positions = {}
        self.bars_processed = 0

    def calculate_signals(self) -> None:
        """
        Calculate trading signals based on MA crossover.
        """
        try:
            # Get current market data from data handler
            if hasattr(self.data_handler, 'get_latest_bars'):
                # For HistoricCSVDataHandler
                for symbol in self.data_handler.symbol_list:
                    bars = self.data_handler.get_latest_bars(symbol, self.long_window)
                    if len(bars) >= self.long_window:
                        self._process_symbol(symbol, bars)
            elif hasattr(self.data_handler, 'symbol_list'):
                # For other data handlers
                for symbol in self.data_handler.symbol_list:
                    self._process_symbol_from_handler(symbol)

        except Exception as e:
            print(f"Error in calculate_signals: {e}")

    def _process_symbol(self, symbol: str, bars: List[pd.Series]) -> None:
        """Process bars for a single symbol."""
        if symbol not in self.positions:
            self.positions[symbol] = False  # False = no position

        try:
            # Extract closing prices
            closes = [bar['close'] for bar in bars if 'close' in bar]
            if len(closes) < self.long_window:
                return

            # Calculate moving averages
            short_ma = np.mean(closes[-self.short_window:])
            long_ma = np.mean(closes[-self.long_window:])

            # Get timestamp from latest bar
            latest_bar = bars[-1]
            timestamp = latest_bar.get('timestamp', datetime.now())

            # Generate signals
            if short_ma > long_ma and not self.positions[symbol]:
                # Generate LONG signal
                signal = SignalEvent(
                    strategy_id=1,
                    symbol=symbol,
                    datetime=timestamp,
                    signal_type='LONG',
                    strength=1.0
                )
                self.events_queue.put(signal)
                self.positions[symbol] = True
                print(f"LONG signal for {symbol} at {timestamp}")

            elif short_ma < long_ma and self.positions[symbol]:
                # Generate EXIT signal
                signal = SignalEvent(
                    strategy_id=1,
                    symbol=symbol,
                    datetime=timestamp,
                    signal_type='EXIT',
                    strength=1.0
                )
                self.events_queue.put(signal)
                self.positions[symbol] = False
                print(f"EXIT signal for {symbol} at {timestamp}")

        except Exception as e:
            print(f"Error processing {symbol}: {e}")

    def _process_symbol_from_handler(self, symbol: str) -> None:
        """Process symbol using data handler interface."""
        try:
            # Try to get recent bars from data handler
            bars = self.data_handler.get_latest_bars(symbol, self.long_window)
            if bars:
                self._process_symbol(symbol, bars)
        except Exception as e:
            print(f"Error getting data for {symbol}: {e}")

    def get_strategy_info(self) -> Dict[str, Any]:
        """Get strategy information."""
        return {
            'name': 'Simple MA Crossover',
            'short_window': self.short_window,
            'long_window': self.long_window,
            'description': 'Generates signals based on short/long MA crossover'
        }
