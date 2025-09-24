#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Broker Port interface."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime
from decimal import Decimal

# Domain imports
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.market_data.timestamp import Timestamp


class BrokerPort(ABC):
    """Port for broker/trading operations."""

    @abstractmethod
    def submit_order(
        self,
        symbol: Symbol,
        quantity: int,
        order_type: str,
        side: str,
        price: Optional[Price] = None,
        stop_price: Optional[Price] = None
    ) -> str:
        """
        Submit an order to the broker.

        Args:
            symbol: Trading symbol
            quantity: Order quantity (positive for buy, negative for sell)
            order_type: Order type (MARKET, LIMIT, STOP, etc.)
            side: BUY or SELL
            price: Limit price for limit orders
            stop_price: Stop price for stop orders

        Returns:
            Order ID for tracking
        """
        pass

    @abstractmethod
    def cancel_order(self, order_id: str) -> bool:
        """
        Cancel an existing order.

        Args:
            order_id: Order ID to cancel

        Returns:
            True if order was successfully cancelled
        """
        pass

    @abstractmethod
    def get_order_status(self, order_id: str) -> Dict[str, Any]:
        """
        Get the current status of an order.

        Args:
            order_id: Order ID to check

        Returns:
            Order status information
        """
        pass

    @abstractmethod
    def get_positions(self) -> Dict[Symbol, Dict[str, Any]]:
        """
        Get current positions for all symbols.

        Returns:
            Dictionary of current positions by symbol
        """
        pass

    @abstractmethod
    def get_account_balance(self) -> Dict[str, Decimal]:
        """
        Get account balance information.

        Returns:
            Account balance by currency
        """
        pass

    @abstractmethod
    def get_trade_history(
        self,
        start_date: Optional[Timestamp] = None,
        end_date: Optional[Timestamp] = None
    ) -> List[Dict[str, Any]]:
        """
        Get historical trade data.

        Args:
            start_date: Start date for trade history
            end_date: End date for trade history

        Returns:
            List of historical trades
        """
        pass
