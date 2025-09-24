#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mean Reversion Strategy for backtesting."""

import numpy as np
import pandas as pd
from typing import Dict, List, Any
from datetime import datetime
from src.domain.services.trading.strategy import Strategy
from src.domain.value_objects.execution.event import SignalEvent

class MeanReversionStrategy(Strategy):
    """
    Mean Reversion Strategy.

    This strategy identifies when a stock price deviates significantly from its
    moving average and bets on the price returning to the mean.
    """

    def __init__(self, data_handler, events_queue, lookback_period: int = 20, zscore_threshold: float = 2.0):
        """
        Initialize the strategy.

        Args:
            data_handler: Data handler providing market data
            events_queue: Queue for sending signals
            lookback_period: Period for calculating mean and std (default: 20)
            zscore_threshold: Z-score threshold for generating signals (default: 2.0)
        """
        self.data_handler = data_handler
        self.events_queue = events_queue
        self.lookback_period = lookback_period
        self.zscore_threshold = zscore_threshold

        # Track position state per symbol
        self.positions = {}
        self.bars_processed = 0

    def calculate_signals(self) -> None:
        """
        Calculate trading signals based on mean reversion.
        """
        try:
            # Get current market data from data handler
            if hasattr(self.data_handler, 'get_latest_bars'):
                # For HistoricCSVDataHandler
                for symbol in self.data_handler.symbol_list:
                    bars = self.data_handler.get_latest_bars(symbol, self.lookback_period)
                    if len(bars) >= self.lookback_period:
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
            if len(closes) < self.lookback_period:
                return

            # Calculate mean and standard deviation
            prices = np.array(closes)
            mean_price = np.mean(prices)
            std_price = np.std(prices)
            current_price = prices[-1]

            # Calculate z-score
            if std_price > 0:
                zscore = (current_price - mean_price) / std_price
            else:
                zscore = 0

            # Get timestamp from latest bar
            latest_bar = bars[-1]
            timestamp = latest_bar.get('timestamp', datetime.now())

            # Generate signals based on z-score
            if zscore < -self.zscore_threshold and not self.positions[symbol]:
                # Price is significantly below mean - BUY signal
                signal = SignalEvent(
                    strategy_id=2,
                    symbol=symbol,
                    datetime=timestamp,
                    signal_type='LONG',
                    strength=1.0
                )
                self.events_queue.put(signal)
                self.positions[symbol] = True
                print(f'BUY signal for {symbol} at {timestamp} (Z-score: {zscore:.2f})')

            elif zscore > self.zscore_threshold and self.positions[symbol]:
                # Price is significantly above mean - SELL signal
                signal = SignalEvent(
                    strategy_id=2,
                    symbol=symbol,
                    datetime=timestamp,
                    signal_type='SELL',
                    strength=1.0
                )
                self.events_queue.put(signal)
                self.positions[symbol] = False
                print(f'SELL signal for {symbol} at {timestamp} (Z-score: {zscore:.2f})')

            elif abs(zscore) < 0.5 and self.positions[symbol]:
                # Price is close to mean - EXIT signal
                signal = SignalEvent(
                    strategy_id=2,
                    symbol=symbol,
                    datetime=timestamp,
                    signal_type='EXIT',
                    strength=1.0
                )
                self.events_queue.put(signal)
                self.positions[symbol] = False
                print(f'EXIT signal for {symbol} at {timestamp} (Z-score: {zscore:.2f})')

        except Exception as e:
            print(f"Error processing {symbol}: {e}")

    def _process_symbol_from_handler(self, symbol: str) -> None:
        """Process symbol using data handler interface."""
        try:
            # Try to get recent bars from data handler
            bars = self.data_handler.get_latest_bars(symbol, self.lookback_period)
            if bars:
                self._process_symbol(symbol, bars)
        except Exception as e:
            print(f"Error getting data for {symbol}: {e}")

    def get_strategy_info(self) -> Dict[str, Any]:
        """Get strategy information."""
        return {
            'name': 'Mean Reversion',
            'lookback_period': self.lookback_period,
            'zscore_threshold': self.zscore_threshold,
            'description': 'Generates signals based on price deviation from mean'
        }
