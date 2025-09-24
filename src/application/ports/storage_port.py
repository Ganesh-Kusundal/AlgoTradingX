#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Storage Port interface."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

# Domain imports
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.market_data.timestamp import Timestamp


class StoragePort(ABC):
    """Port for data storage operations."""

    @abstractmethod
    def save_market_data(
        self,
        symbol: Symbol,
        data: List[Dict[str, Any]]
    ) -> bool:
        """
        Save market data to storage.

        Args:
            symbol: Trading symbol
            data: Market data to save

        Returns:
            True if data was saved successfully
        """
        pass

    @abstractmethod
    def load_market_data(
        self,
        symbol: Symbol,
        start_date: Timestamp,
        end_date: Timestamp
    ) -> List[Dict[str, Any]]:
        """
        Load market data from storage.

        Args:
            symbol: Trading symbol
            start_date: Start date for data
            end_date: End date for data

        Returns:
            Market data for the specified range
        """
        pass

    @abstractmethod
    def save_strategy_results(
        self,
        strategy_name: str,
        results: Dict[str, Any]
    ) -> bool:
        """
        Save strategy backtest results.

        Args:
            strategy_name: Name of the strategy
            results: Strategy results to save

        Returns:
            True if results were saved successfully
        """
        pass

    @abstractmethod
    def load_strategy_results(
        self,
        strategy_name: str,
        start_date: Optional[Timestamp] = None,
        end_date: Optional[Timestamp] = None
    ) -> List[Dict[str, Any]]:
        """
        Load strategy backtest results.

        Args:
            strategy_name: Name of the strategy
            start_date: Start date for results
            end_date: End date for results

        Returns:
            Strategy results for the specified period
        """
        pass

    @abstractmethod
    def save_configuration(
        self,
        config_name: str,
        config_data: Dict[str, Any]
    ) -> bool:
        """
        Save configuration data.

        Args:
            config_name: Name of the configuration
            config_data: Configuration data to save

        Returns:
            True if configuration was saved successfully
        """
        pass

    @abstractmethod
    def load_configuration(self, config_name: str) -> Dict[str, Any]:
        """
        Load configuration data.

        Args:
            config_name: Name of the configuration

        Returns:
            Configuration data
        """
        pass
