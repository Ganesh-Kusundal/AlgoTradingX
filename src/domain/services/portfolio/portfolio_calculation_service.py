#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Portfolio Calculation Service

Pure domain service containing portfolio calculation business logic.
NO infrastructure dependencies - only pure calculations and business rules.
"""

from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, List, Optional
from dataclasses import dataclass

from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.portfolio.quantity import Quantity
from src.domain.value_objects.portfolio.money import Money
from src.domain.entities.portfolio.position import Position


@dataclass
class PositionCalculationResult:
    """Result of position calculation with breakdown."""
    new_quantity: Quantity
    new_average_price: Price
    total_cost: Money
    quantity_change: Quantity
    cost_basis_change: Money


@dataclass
class PortfolioValuation:
    """Complete portfolio valuation result."""
    total_value: Money
    cash_balance: Money
    positions_value: Money
    unrealized_pnl: Money
    position_count: int
    position_breakdown: Dict[str, Dict[str, Decimal]]


class PortfolioCalculationService:
    """
    Pure domain service for portfolio calculations.
    
    Contains all business logic for:
    - Position averaging calculations
    - Portfolio valuation
    - P&L calculations
    - Risk metrics
    
    NO infrastructure dependencies - pure mathematical business logic.
    """
    
    @staticmethod
    def calculate_position_average(
        existing_position: Position,
        additional_quantity: Quantity,
        additional_price: Price
    ) -> PositionCalculationResult:
        """
        Calculate new average price when adding to existing position.
        
        Business Rules:
        - Uses weighted average calculation
        - Maintains precision with Decimal arithmetic
        - Validates all inputs for business rules
        
        Args:
            existing_position: Current position
            additional_quantity: Quantity being added
            additional_price: Price of additional shares
            
        Returns:
            Complete calculation result with breakdown
            
        Raises:
            ValueError: If business rules are violated
        """
        if additional_quantity.value <= 0:
            raise ValueError("Additional quantity must be positive")
            
        if additional_price.value <= 0:
            raise ValueError("Additional price must be positive")
        
        # Calculate weighted average
        existing_cost = existing_position.average_price.value * existing_position.quantity.value
        additional_cost = additional_price.value * additional_quantity.value
        total_cost = existing_cost + additional_cost
        
        new_quantity_value = existing_position.quantity.value + additional_quantity.value
        new_average_price_value = (total_cost / new_quantity_value).quantize(
            Decimal('0.00000000000001'), 
            rounding=ROUND_HALF_UP
        )
        
        return PositionCalculationResult(
            new_quantity=Quantity(value=new_quantity_value),
            new_average_price=Price(value=new_average_price_value),
            total_cost=Money(value=total_cost),
            quantity_change=additional_quantity,
            cost_basis_change=Money(value=additional_cost)
        )
    
    @staticmethod
    def calculate_position_reduction(
        existing_position: Position,
        reduction_quantity: Quantity
    ) -> PositionCalculationResult:
        """
        Calculate result of reducing position size.
        
        Business Rules:
        - Cannot reduce more than current position
        - Average price remains same for remaining shares
        - Realizes P&L on sold portion
        
        Args:
            existing_position: Current position
            reduction_quantity: Quantity being removed
            
        Returns:
            Calculation result with new position details
        """
        if reduction_quantity.value <= 0:
            raise ValueError("Reduction quantity must be positive")
            
        if reduction_quantity.value > existing_position.quantity.value:
            raise ValueError("Cannot reduce position by more than current quantity")
        
        new_quantity_value = existing_position.quantity.value - reduction_quantity.value
        # Average price stays the same for remaining shares
        average_price = existing_position.average_price
        
        realized_cost = existing_position.average_price.value * reduction_quantity.value
        
        return PositionCalculationResult(
            new_quantity=Quantity(value=new_quantity_value),
            new_average_price=average_price,
            total_cost=Money(value=realized_cost),
            quantity_change=Quantity(value=-reduction_quantity.value),
            cost_basis_change=Money(value=-realized_cost)
        )
    
    @staticmethod
    def calculate_portfolio_valuation(
        cash_balance: Money,
        positions: Dict[str, Position],
        current_prices: Dict[str, Price]
    ) -> PortfolioValuation:
        """
        Calculate complete portfolio valuation at current market prices.
        
        Business Rules:
        - Uses current market prices for positions
        - Includes unrealized P&L calculations
        - Handles missing price data gracefully
        
        Args:
            cash_balance: Current cash balance
            positions: All portfolio positions
            current_prices: Current market prices by symbol
            
        Returns:
            Complete portfolio valuation
        """
        positions_value = Money.zero()
        unrealized_pnl = Money.zero()
        position_breakdown = {}
        
        for symbol, position in positions.items():
            current_price = current_prices.get(symbol)
            if current_price is None:
                # Use cost basis if no current price available
                position_value = Money(value=position.get_cost_basis())
                position_pnl = Money.zero()
            else:
                position_value = Money(value=current_price.value * position.quantity.value)
                position_pnl = Money(value=position_value.value - position.get_cost_basis())
            
            positions_value = Money(value=positions_value.value + position_value.value)
            unrealized_pnl = Money(value=unrealized_pnl.value + position_pnl.value)
            
            position_breakdown[symbol] = {
                'quantity': position.quantity.value,
                'average_price': position.average_price.value,
                'current_price': current_price.value if current_price else position.average_price.value,
                'market_value': position_value.value,
                'cost_basis': Decimal(str(position.get_cost_basis())),
                'unrealized_pnl': position_pnl.value,
                'unrealized_pnl_percent': (position_pnl.value / Decimal(str(position.get_cost_basis())) * Decimal('100')) if position.get_cost_basis() > 0 else Decimal('0')
            }
        
        total_value = Money(value=cash_balance.value + positions_value.value)
        
        return PortfolioValuation(
            total_value=total_value,
            cash_balance=cash_balance,
            positions_value=positions_value,
            unrealized_pnl=unrealized_pnl,
            position_count=len(positions),
            position_breakdown=position_breakdown
        )
    
    @staticmethod
    def calculate_position_size_limit(
        portfolio_value: Money,
        max_position_percent: Decimal = Decimal('0.10')  # 10% max by default
    ) -> Money:
        """
        Calculate maximum allowed position size based on portfolio value.
        
        Business Rule: No single position should exceed X% of portfolio value.
        
        Args:
            portfolio_value: Total portfolio value
            max_position_percent: Maximum position as percentage of portfolio
            
        Returns:
            Maximum position size in dollar amount
        """
        if not (Decimal('0') < max_position_percent <= Decimal('1')):
            raise ValueError("Max position percent must be between 0 and 1")
            
        max_position_value = portfolio_value.value * max_position_percent
        return Money(value=max_position_value)
    
    @staticmethod
    def validate_portfolio_rules(
        cash_balance: Money,
        new_position_value: Money,
        portfolio_total: Money,
        max_position_percent: Decimal = Decimal('0.10')
    ) -> List[str]:
        """
        Validate portfolio business rules before executing trade.
        
        Returns list of rule violations (empty if all rules pass).
        """
        violations = []
        
        # Rule 1: Must have sufficient cash
        if new_position_value.value > cash_balance.value:
            violations.append(f"Insufficient cash: Need {new_position_value.value}, have {cash_balance.value}")
        
        # Rule 2: Position size limit
        max_position_value = PortfolioCalculationService.calculate_position_size_limit(
            portfolio_total, max_position_percent
        )
        if new_position_value.value > max_position_value.value:
            violations.append(f"Position too large: {new_position_value.value} exceeds limit {max_position_value.value}")
        
        # Rule 3: Cash cannot go negative
        remaining_cash = cash_balance.value - new_position_value.value
        if remaining_cash < 0:
            violations.append(f"Trade would result in negative cash balance: {remaining_cash}")
        
        return violations

