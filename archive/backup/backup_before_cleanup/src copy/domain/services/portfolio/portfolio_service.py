"""
Portfolio Service - SOLID Principles Implementation
Follows Single Responsibility Principle and Dependency Inversion Principle
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from uuid import UUID
from decimal import Decimal

from src.domain.value_objects import Symbol, Price, Quantity, Money
from src.domain.entities.portfolio.portfolio import Portfolio
from src.domain.entities.portfolio.position import Position
from src.domain.events.portfolio.simple_portfolio_events import (
    PositionOpened, PositionClosed, PositionUpdated, PortfolioValueUpdated
)
from src.shared.interfaces.repository import Repository
from src.shared.events.domain_event import EventBus


class PositionCalculationService(ABC):
    """
    Position calculation service interface following Dependency Inversion Principle.
    """
    
    @abstractmethod
    async def calculate_position_value(self, position: Position, current_price: Price) -> Money:
        """Calculate current value of a position."""
        pass

    @abstractmethod
    async def calculate_average_price(self, existing_position: Position, new_quantity: Quantity, new_price: Price) -> Price:
        """Calculate new average price when adding to position."""
        pass


class PortfolioValuationService(ABC):
    """
    Portfolio valuation service interface following Dependency Inversion Principle.
    """
    
    @abstractmethod
    async def calculate_portfolio_value(self, portfolio: Portfolio) -> Money:
        """Calculate total portfolio value."""
        pass

    @abstractmethod
    async def get_current_prices(self, symbols: List[Symbol]) -> Dict[Symbol, Price]:
        """Get current market prices for symbols."""
        pass


class PortfolioService:
    """
    Portfolio service following Single Responsibility Principle.
    Handles only portfolio-related business logic.
    """
    
    def __init__(
        self,
        portfolio_repository: Repository[Portfolio],
        position_repository: Repository[Position],
        position_calculation_service: PositionCalculationService,
        valuation_service: PortfolioValuationService,
        event_bus: EventBus
    ):
        self._portfolio_repository = portfolio_repository
        self._position_repository = position_repository
        self._position_calculation_service = position_calculation_service
        self._valuation_service = valuation_service
        self._event_bus = event_bus

    async def create_portfolio(self, name: str, initial_cash: Money) -> Portfolio:
        """
        Create a new portfolio.
        """
        portfolio = Portfolio(
            name=name,
            cash_balance=initial_cash,
            positions={}
        )

        saved_portfolio = await self._portfolio_repository.save(portfolio)
        return saved_portfolio

    async def add_position(
        self,
        portfolio_id: UUID,
        symbol: Symbol,
        quantity: Quantity,
        price: Price
    ) -> Position:
        """
        Add or update a position in the portfolio.
        """
        # Get portfolio
        portfolio = await self._portfolio_repository.find_by_id(portfolio_id)
        if not portfolio:
            raise ValueError(f"Portfolio {portfolio_id} not found")

        # Check if position already exists
        existing_position = portfolio.positions.get(symbol.value)
        
        if existing_position:
            # Update existing position
            new_quantity = Quantity(existing_position.quantity.value + quantity.value)
            new_average_price = await self._position_calculation_service.calculate_average_price(
                existing_position, quantity, price
            )
            
            existing_position.quantity = new_quantity
            existing_position.average_price = new_average_price
            
            updated_position = await self._position_repository.save(existing_position)
            
            # Update portfolio
            portfolio.positions[symbol.value] = updated_position
            await self._portfolio_repository.save(portfolio)
            
            # Publish event
            position_updated_event = PositionUpdated(
                symbol=symbol,
                new_quantity=new_quantity,
                new_average_price=new_average_price,
                portfolio_id=str(portfolio_id)
            )
            await self._event_bus.publish(position_updated_event)
            
            return updated_position
        else:
            # Create new position
            new_position = Position(
                symbol=symbol,
                quantity=quantity,
                average_price=price
            )
            
            saved_position = await self._position_repository.save(new_position)
            
            # Update portfolio
            portfolio.positions[symbol.value] = saved_position
            await self._portfolio_repository.save(portfolio)
            
            # Publish event
            position_opened_event = PositionOpened(
                symbol=symbol,
                quantity=quantity,
                entry_price=price,
                portfolio_id=str(portfolio_id)
            )
            await self._event_bus.publish(position_opened_event)
            
            return saved_position

    async def remove_position(self, portfolio_id: UUID, symbol: Symbol) -> Money:
        """
        Remove a position from the portfolio and return realized P&L.
        """
        # Get portfolio
        portfolio = await self._portfolio_repository.find_by_id(portfolio_id)
        if not portfolio:
            raise ValueError(f"Portfolio {portfolio_id} not found")

        # Get position
        position = portfolio.positions.get(symbol.value)
        if not position:
            raise ValueError(f"Position for {symbol.value} not found in portfolio")

        # Calculate current price and P&L
        current_prices = await self._valuation_service.get_current_prices([symbol])
        current_price = current_prices[symbol]
        
        position_value = await self._position_calculation_service.calculate_position_value(
            position, current_price
        )
        
        cost_basis = Money(position.average_price.value * position.quantity.value)
        realized_pnl = Money(position_value.value - cost_basis.value)

        # Update portfolio cash balance
        portfolio.cash_balance = Money(portfolio.cash_balance.value + position_value.value)
        del portfolio.positions[symbol.value]
        
        await self._portfolio_repository.save(portfolio)
        await self._position_repository.delete(position.id)

        # Publish event
        position_closed_event = PositionClosed(
            symbol=symbol,
            quantity=position.quantity,
            exit_price=current_price,
            portfolio_id=str(portfolio_id),
            pnl=realized_pnl
        )
        await self._event_bus.publish(position_closed_event)

        return realized_pnl

    async def update_portfolio_value(self, portfolio_id: UUID) -> Money:
        """
        Update and return current portfolio value.
        """
        # Get portfolio
        portfolio = await self._portfolio_repository.find_by_id(portfolio_id)
        if not portfolio:
            raise ValueError(f"Portfolio {portfolio_id} not found")

        # Calculate current value
        total_value = await self._valuation_service.calculate_portfolio_value(portfolio)
        
        # Update portfolio
        portfolio.last_updated = datetime.utcnow()
        await self._portfolio_repository.save(portfolio)

        # Publish event
        value_updated_event = PortfolioValueUpdated(
            portfolio_id=str(portfolio_id),
            total_value=total_value,
            cash_balance=portfolio.cash_balance,
            positions_value=Money(total_value.value - portfolio.cash_balance.value)
        )
        await self._event_bus.publish(value_updated_event)

        return total_value

    async def get_portfolio_summary(self, portfolio_id: UUID) -> Dict[str, any]:
        """
        Get portfolio summary information.
        """
        # Get portfolio
        portfolio = await self._portfolio_repository.find_by_id(portfolio_id)
        if not portfolio:
            raise ValueError(f"Portfolio {portfolio_id} not found")

        # Calculate current value
        total_value = await self._valuation_service.calculate_portfolio_value(portfolio)
        
        return {
            'portfolio_id': str(portfolio_id),
            'name': portfolio.name,
            'cash_balance': float(portfolio.cash_balance.value),
            'total_value': float(total_value.value),
            'positions_count': len(portfolio.positions),
            'last_updated': portfolio.last_updated.isoformat() if portfolio.last_updated else None
        }