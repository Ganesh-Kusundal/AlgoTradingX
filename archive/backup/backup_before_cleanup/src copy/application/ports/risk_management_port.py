#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Risk Management Port interface."""

from abc import ABC, abstractmethod
from typing import Dict, Any

# Domain imports
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.market_data.symbol import Symbol


class RiskManagementPort(ABC):
    """Port for risk management operations."""

    @abstractmethod
    def check_position_limits(
        self,
        symbol: Symbol,
        quantity: int,
        current_positions: Dict[Symbol, int]
    ) -> bool:
        """
        Check if a position is within risk limits.

        Args:
            symbol: Trading symbol
            quantity: Proposed position quantity
            current_positions: Current positions by symbol

        Returns:
            True if position is within limits
        """
        pass

    @abstractmethod
    def calculate_portfolio_risk(
        self,
        positions: Dict[Symbol, Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Calculate overall portfolio risk metrics.

        Args:
            positions: Current positions by symbol

        Returns:
            Risk metrics including VaR, exposure, etc.
        """
        pass

    @abstractmethod
    def validate_order(
        self,
        symbol: Symbol,
        quantity: int,
        price: Price,
        order_type: str
    ) -> bool:
        """
        Validate an order against risk rules.

        Args:
            symbol: Trading symbol
            quantity: Order quantity
            price: Order price
            order_type: Type of order

        Returns:
            True if order passes validation
        """
        pass
