#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Data handlers for market data access."""

from abc import ABCMeta, abstractmethod
from typing import List, Iterator
from queue import Queue
import numpy as np
import pandas as pd

from .event import MarketEvent
from .market_data_fetcher import MarketDataFetcher
from .repository import MarketDataRepository
from .exceptions import DatabaseError

class DataHandler(metaclass=ABCMeta):
    """
    Abstract base class providing interface for data handlers.
    Both live and historic data handlers should inherit from this.
    """
    def __init__(self, events_queue: Queue, *args, **kwargs):
        self.events_queue = events_queue
        
    @abstractmethod
    def update_bars(self) -> Iterator[MarketEvent]:
        """Yield market events from latest bars."""
        raise NotImplementedError("Should implement update_bars()")
        
    @abstractmethod
    def get_latest_bars(self, symbol: str, N: int = 1) -> List[pd.Series]:
        """Get last N bars for a symbol."""
        raise NotImplementedError("Should implement get_latest_bars()")
        
    @abstractmethod
    def get_latest_bar_value(self, symbol: str, val_type: str) -> float:
        """Get a specific value (OHLCV) from latest bar."""
        raise NotImplementedError("Should implement get_latest_bar_value()")

class HistoricCSVDataHandler(DataHandler):
    """
    HistoricCSVDataHandler is designed to read CSV files for
    each requested symbol from disk and provide an interface
    to obtain the "latest" bar in a manner identical to a live
    trading interface.
    """
    def __init__(self, events, csv_dir, symbol_list):
        """
        Initialises the historic data handler by requesting
        the location of the CSV files and a list of symbols.

        It will be assumed that all files are of the form
        'symbol.csv', where symbol is a string in the list.

        Parameters:
        events - The Event Queue.
        csv_dir - Absolute directory path to the CSV files.
        symbol_list - A list of symbol strings.
        """
        self.events = events
        self.csv_dir = csv_dir
        self.symbol_list = symbol_list
        self.symbol_data = {}
        self.latest_symbol_data = {}
        self.continue_backtest = True
        self._open_convert_csv_files()

    def _open_convert_csv_files(self):
        """
        Opens the CSV files from the data directory, converting
        them into pandas DataFrames within a symbol dictionary.

        For this handler it will be assumed that the data is
        taken from Yahoo. Thus its format will be respected.
        """
        comb_index = None
        for s in self.symbol_list:
            # Load the CSV file with no header information, indexed on date
            self.symbol_data[s] = pd.io.parsers.read_csv(
                os.path.join(self.csv_dir, '%s.csv' % s),
                header=0, index_col=0, parse_dates=True,
                names=['datetime', 'open', 'high',
                       'low', 'close', 'volume', 'adj_close']
            ).sort()
            # Combine the index to pad forward values
            if comb_index is None:
                comb_index = self.symbol_data[s].index
            else:
                comb_index = comb_index.union(self.symbol_data[s].index)

            # Set the latest symbol_data to None
            self.latest_symbol_data[s] = []
            # Reindex the dataframes
        for s in self.symbol_list:
            self.symbol_data[s] = self.symbol_data[s].reindex(
                index=comb_index, method='pad').iterrows()

    def _get_new_bar(self, symbol):
        """
        Returns the latest bar from the data feed.
        """
        for b in self.symbol_data[symbol]:
            yield b

    def get_latest_bar(self, symbol):
        """
        Returns the last bar from the latest_symbol_list.
        """
        try:
            bars_list = self.latest_symbol_data[symbol]
        except KeyError:
            print("That symbol is not available in the historical data set.")
            raise
        else:
            return bars_list[-1]

    def get_latest_bars(self, symbol, N=1):
        """
        Returns the last N bars from the latest_symbol_list,
        or N-k if less available.
        """
        try:
            bars_list = self.latest_symbol_data[symbol]
        except KeyError:
            print("That symbol is not available in the historical data set.")
            raise
        else:
            return bars_list[-N:]

    def get_latest_bar_datetime(self, symbol):
        """
        Returns a Python datetime object for the last bar.
        """
        try:
            bars_list = self.latest_symbol_data[symbol]
        except KeyError:
            print("That symbol is not available in the historical data set.")
            raise
        else:
            return bars_list[-1][0]

    def get_latest_bar_value(self, symbol, val_type):
        """
        Returns one of the Open, High, Low, Close, Volume or OI
        values from the pandas Bar series object.
        """
        try:
            bars_list = self.latest_symbol_data[symbol]
        except KeyError:
            print("That symbol is not available in the historical data set.")
            raise
        else:
            return getattr(bars_list[-1][1], val_type)

    def get_latest_bars_values(self, symbol, val_type, N=1):
        """
        Returns the last N bar values from the latest_symbol_list,
        or N-k if less available.
        """
        try:
            bars_list = self.get_latest_bars(symbol, N)
        except KeyError:
            print("That symbol is not available in the historical data set.")
            raise
        else:
            return np.array([getattr(b[1], val_type) for b in bars_list])

    def update_bars(self):
        """
        Pushes the latest bar to the latest_symbol_data structure
        for all symbols in the symbol list.
        """
        for s in self.symbol_list:
            try:
                bar = next(self._get_new_bar(s))
            except StopIteration:
                self.continue_backtest = False
            else:
                if bar is not None:
                    self.latest_symbol_data[s].append(bar)
                self.events.put(MarketEvent())

class PartitionedDataHandler(DataHandler):
    """
    Repository-based data handler for partitioned market data.
    Uses MarketDataFetcher to load and cache bars efficiently.
    """
    def __init__(
        self, 
        events_queue: Queue,
        market_data_repo: MarketDataRepository,
        symbols: List[str],
        start_date: str,
        end_date: str
    ):
        """
        Initialize handler with data access components.
        
        Args:
            events_queue: Queue for publishing events
            market_data_repo: Repository for market data access
            symbols: List of symbols to track
            start_date: Start date string (YYYY-MM-DD)
            end_date: End date string (YYYY-MM-DD)
        """
        super().__init__(events_queue)
        self.symbols = symbols
        self.start_date = start_date
        self.end_date = end_date
        
        # Initialize data fetcher with repository
        self.data_fetcher = MarketDataFetcher(market_data_repo)
        
        # Cache state
        self.bars = None
        self.current_bar_index = 0
        self.symbol_data = {s: [] for s in symbols}  # Latest bars for each symbol
        self.continue_backtest = True

    def update_bars(self) -> Iterator[MarketEvent]:
        """
        Load bars and yield market events sequentially.
        Maintains chronological order to avoid lookahead bias.
        """
        if self.bars is None:
            try:
                self.bars = self.data_fetcher.get_bars(
                    symbols=self.symbols,
                    start_date=self.start_date,
                    end_date=self.end_date
                )
                if self.bars.empty:
                    raise ValueError("No bars loaded")
            except Exception as e:
                self.continue_backtest = False
                raise DatabaseError(f"Failed to load bars: {str(e)}")

        # Process bars in chronological order
        while self.continue_backtest and self.current_bar_index < len(self.bars):
            bar = self.bars.iloc[self.current_bar_index]
            
            # Update latest bars for symbol
            self.symbol_data[bar['symbol']].append(bar)
            
            # Create and yield market event
            event = MarketEvent(
                timestamp=bar['timestamp'],
                symbol=bar['symbol'],
                open=bar['open'],
                high=bar['high'],
                low=bar['low'],
                close=bar['close'],
                volume=bar['volume']
            )
            self.events_queue.put(event)
            yield event
            
            self.current_bar_index += 1

        # End backtest when no more bars
        if self.current_bar_index >= len(self.bars):
            self.continue_backtest = False

    def get_latest_bars(self, symbol: str, N: int = 1) -> List[pd.Series]:
        """
        Get last N bars for a symbol.
        
        Args:
            symbol: Symbol string
            N: Number of bars to return (default 1)

        Returns:
            List of N bars as pandas Series
        """
        try:
            bars_list = self.symbol_data[symbol]
            return bars_list[-N:]
        except KeyError:
            raise KeyError(f"Symbol {symbol} not found in data")
        except IndexError:
            return []
            
    def get_latest_bar_value(self, symbol: str, val_type: str) -> float:
        """
        Get a specific value from the latest bar.
        
        Args:
            symbol: Symbol string
            val_type: Value type (open, high, low, close, volume)
            
        Returns:
            Float value from latest bar
        """
        try:
            bars = self.get_latest_bars(symbol)
            if not bars:
                return None
            return bars[-1][val_type.lower()]
        except (KeyError, AttributeError):
            raise ValueError(f"Invalid value type {val_type} for {symbol}")
            
    def get_latest_bars_values(self, symbol: str, val_type: str, N: int = 1) -> np.ndarray:
        """
        Get array of latest bar values.
        
        Args:
            symbol: Symbol string
            val_type: Value type (open, high, low, close, volume)
            N: Number of bars (default 1)
            
        Returns:
            Numpy array of values
        """
        bars = self.get_latest_bars(symbol, N)
        return np.array([bar[val_type.lower()] for bar in bars])