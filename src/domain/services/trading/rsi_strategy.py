#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""RSI Strategy for backtesting."""

import numpy as np
import pandas as pd
from typing import Dict, List, Any
from datetime import datetime
from src.domain.services.trading.strategy import Strategy
from src.domain.value_objects.execution.event import SignalEvent

class RSIStrategy(Strategy):
    """
    RSI (Relative Strength Index) Strategy.

    This strategy generates BUY signals when RSI is oversold (below 30)
    and SELL signals when RSI is overbought (above 70).
    """

    def __init__(self, data_handler, events_queue, rsi_period: int = 14, oversold_level: float = 30.0, overbought_level: float = 70.0):
        """
        Initialize the strategy.

        Args:
            data_handler: Data handler providing market data
            events_queue: Queue for sending signals
            rsi_period: Period for RSI calculation (default: 14)
            oversold_level: RSI level considered oversold (default: 30)
            overbought_level: RSI level considered overbought (default: 70)
        """
        self.data_handler = data_handler
        self.events_queue = events_queue
        self.rsi_period = rsi_period
        self.oversold_level = oversold_level
        self.overbought_level = overbought_level

        # Track position state per symbol
        self.positions = {}
        self.bars_processed = 0

    def calculate_signals(self) -> None:
        """
        Calculate trading signals based on RSI.
        """
        try:
            # Get current market data from data handler
            if hasattr(self.data_handler, 'get_latest_bars'):
                # For HistoricCSVDataHandler
                for symbol in self.data_handler.symbol_list:
                    bars = self.data_handler.get_latest_bars(symbol, self.rsi_period + 1)
                    if len(bars) >= self.rsi_period + 1:
                        self._process_symbol(symbol, bars)
            elif hasattr(self.data_handler, 'symbol_list'):
                # For other data handlers
                for symbol in self.data_handler.symbol_list:
                    self._process_symbol_from_handler(symbol)

        except Exception as e:
            print(f"Error in calculate_signals: {e}")

    def _calculate_rsi(self, prices: np.ndarray) -> float:
        """Calculate RSI for given price series."""
        if len(prices) < self.rsi_period + 1:
            return 50.0  # Neutral value

        # Calculate price changes
        price_changes = np.diff(prices)

        # Separate gains and losses
        gains = np.where(price_changes > 0, price_changes, 0)
        losses = np.where(price_changes < 0, -price_changes, 0)

        # Calculate average gains and losses
        avg_gain = np.mean(gains[-self.rsi_period:])
        avg_loss = np.mean(losses[-self.rsi_period:])

        # Calculate RSI
        if avg_loss == 0:
            return 100.0  # All gains, RSI = 100
        elif avg_gain == 0:
            return 0.0    # All losses, RSI = 0
        else:
            rs = avg_gain / avg_loss
            rsi = 100 - (100 / (1 + rs))
            return rsi

    def _process_symbol(self, symbol: str, bars: List[pd.Series]) -> None:
        """Process bars for a single symbol."""
        if symbol not in self.positions:
            self.positions[symbol] = False  # False = no position

        try:
            # Extract closing prices
            closes = [bar['close'] for bar in bars if 'close' in bar]
            if len(closes) < self.rsi_period + 1:
                return

            # Calculate RSI
            prices = np.array(closes)
            rsi = self._calculate_rsi(prices)

            # Get timestamp from latest bar
            latest_bar = bars[-1]
            timestamp = latest_bar.get('timestamp', datetime.now())

            # Generate signals based on RSI
            if rsi < self.oversold_level and not self.positions[symbol]:
                # RSI is oversold - BUY signal
                signal = SignalEvent(
                    strategy_id=3,
                    symbol=symbol,
                    datetime=timestamp,
                    signal_type='LONG',
                    strength=1.0
                )
                self.events_queue.put(signal)
                self.positions[symbol] = True
                print(f'BUY signal for {symbol} at {timestamp} (RSI: {rsi:.2f})')

            elif rsi > self.overbought_level and self.positions[symbol]:
                # RSI is overbought - SELL signal
                signal = SignalEvent(
                    strategy_id=3,
                    symbol=symbol,
                    datetime=timestamp,
                    signal_type='EXIT',
                    strength=1.0
                )
                self.events_queue.put(signal)
                self.positions[symbol] = False
                print(f'SELL signal for {symbol} at {timestamp} (RSI: {rsi:.2f})')

        except Exception as e:
            print(f"Error processing {symbol}: {e}")

    def _process_symbol_from_handler(self, symbol: str) -> None:
        """Process symbol using data handler interface."""
        try:
            # Try to get recent bars from data handler
            bars = self.data_handler.get_latest_bars(symbol, self.rsi_period + 1)
            if bars:
                self._process_symbol(symbol, bars)
        except Exception as e:
            print(f"Error getting data for {symbol}: {e}")

    def get_strategy_info(self) -> Dict[str, Any]:
        """Get strategy information."""
        return {
            'name': 'RSI Strategy',
            'rsi_period': self.rsi_period,
            'oversold_level': self.oversold_level,
            'overbought_level': self.overbought_level,
            'description': 'Generates signals based on RSI overbought/oversold levels'
        }
