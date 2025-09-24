#!/usr/bin/env python3
"""
Segregated Interfaces
Implements Interface Segregation Principle by creating focused, role-specific interfaces
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime
from decimal import Decimal

from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.portfolio.quantity import Quantity
from src.domain.value_objects.portfolio.money import Money


# Data Access Interfaces
class IDataReader(ABC):
    """Interface for reading data operations only."""
    
    @abstractmethod
    def read_market_data(self, symbol: Symbol, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """Read market data for a symbol."""
        pass
    
    @abstractmethod
    def read_portfolio_data(self, portfolio_id: str) -> Dict[str, Any]:
        """Read portfolio data."""
        pass


class IDataWriter(ABC):
    """Interface for writing data operations only."""
    
    @abstractmethod
    def write_market_data(self, symbol: Symbol, data: List[Dict[str, Any]]) -> None:
        """Write market data for a symbol."""
        pass
    
    @abstractmethod
    def write_portfolio_data(self, portfolio_id: str, data: Dict[str, Any]) -> None:
        """Write portfolio data."""
        pass


class IDataQuery(ABC):
    """Interface for query operations only."""
    
    @abstractmethod
    def query_symbols(self, criteria: Dict[str, Any]) -> List[Symbol]:
        """Query symbols based on criteria."""
        pass
    
    @abstractmethod
    def query_performance_metrics(self, portfolio_id: str, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Query performance metrics."""
        pass


# Trading Interfaces
class ISignalGenerator(ABC):
    """Interface for generating trading signals only."""
    
    @abstractmethod
    def generate_signal(self, market_data: Dict[str, Any]) -> Optional[str]:
        """Generate a trading signal."""
        pass


class IOrderPlacer(ABC):
    """Interface for placing orders only."""
    
    @abstractmethod
    def place_order(self, symbol: Symbol, quantity: Quantity, price: Price, order_type: str) -> str:
        """Place an order."""
        pass


class IOrderCanceler(ABC):
    """Interface for canceling orders only."""
    
    @abstractmethod
    def cancel_order(self, order_id: str) -> bool:
        """Cancel an order."""
        pass


class IOrderStatusChecker(ABC):
    """Interface for checking order status only."""
    
    @abstractmethod
    def get_order_status(self, order_id: str) -> str:
        """Get order status."""
        pass


# Portfolio Interfaces
class IPositionTracker(ABC):
    """Interface for tracking positions only."""
    
    @abstractmethod
    def get_position(self, symbol: Symbol) -> Quantity:
        """Get current position for a symbol."""
        pass
    
    @abstractmethod
    def update_position(self, symbol: Symbol, quantity_change: Quantity) -> None:
        """Update position for a symbol."""
        pass


class ICashManager(ABC):
    """Interface for managing cash only."""
    
    @abstractmethod
    def get_cash_balance(self) -> Money:
        """Get current cash balance."""
        pass
    
    @abstractmethod
    def update_cash_balance(self, amount: Money) -> None:
        """Update cash balance."""
        pass


class IPortfolioCalculator(ABC):
    """Interface for portfolio calculations only."""
    
    @abstractmethod
    def calculate_portfolio_value(self) -> Money:
        """Calculate total portfolio value."""
        pass
    
    @abstractmethod
    def calculate_position_value(self, symbol: Symbol) -> Money:
        """Calculate position value for a symbol."""
        pass


# Risk Management Interfaces
class IRiskChecker(ABC):
    """Interface for checking risk limits only."""
    
    @abstractmethod
    def check_position_limit(self, symbol: Symbol, quantity: Quantity) -> bool:
        """Check if position exceeds limit."""
        pass
    
    @abstractmethod
    def check_portfolio_limit(self, portfolio_value: Money) -> bool:
        """Check if portfolio exceeds limit."""
        pass


class IRiskCalculator(ABC):
    """Interface for calculating risk metrics only."""
    
    @abstractmethod
    def calculate_var(self, portfolio_value: Money, confidence_level: float) -> Money:
        """Calculate Value at Risk."""
        pass
    
    @abstractmethod
    def calculate_sharpe_ratio(self, returns: List[Decimal], risk_free_rate: Decimal) -> Decimal:
        """Calculate Sharpe ratio."""
        pass


# Performance Interfaces
class IPerformanceTracker(ABC):
    """Interface for tracking performance only."""
    
    @abstractmethod
    def track_trade(self, symbol: Symbol, quantity: Quantity, price: Price, timestamp: datetime) -> None:
        """Track a trade."""
        pass
    
    @abstractmethod
    def get_performance_metrics(self, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Get performance metrics."""
        pass


class IPerformanceAnalyzer(ABC):
    """Interface for analyzing performance only."""
    
    @abstractmethod
    def analyze_returns(self, returns: List[Decimal]) -> Dict[str, Any]:
        """Analyze returns."""
        pass
    
    @abstractmethod
    def analyze_drawdown(self, portfolio_values: List[Money]) -> Dict[str, Any]:
        """Analyze drawdown."""
        pass


# Configuration Interfaces
class IConfigurationReader(ABC):
    """Interface for reading configuration only."""
    
    @abstractmethod
    def get_config_value(self, key: str) -> Any:
        """Get configuration value."""
        pass
    
    @abstractmethod
    def get_config_section(self, section: str) -> Dict[str, Any]:
        """Get configuration section."""
        pass


class IConfigurationWriter(ABC):
    """Interface for writing configuration only."""
    
    @abstractmethod
    def set_config_value(self, key: str, value: Any) -> None:
        """Set configuration value."""
        pass
    
    @abstractmethod
    def set_config_section(self, section: str, values: Dict[str, Any]) -> None:
        """Set configuration section."""
        pass


# Event Interfaces
class IEventPublisher(ABC):
    """Interface for publishing events only."""
    
    @abstractmethod
    def publish_event(self, event: Any) -> None:
        """Publish an event."""
        pass


class IEventSubscriber(ABC):
    """Interface for subscribing to events only."""
    
    @abstractmethod
    def subscribe_to_event(self, event_type: type, handler: callable) -> None:
        """Subscribe to an event type."""
        pass


class IEventHandler(ABC):
    """Interface for handling events only."""
    
    @abstractmethod
    def handle_event(self, event: Any) -> None:
        """Handle an event."""
        pass


# Notification Interfaces
class INotificationSender(ABC):
    """Interface for sending notifications only."""
    
    @abstractmethod
    def send_notification(self, message: str, recipient: str) -> bool:
        """Send a notification."""
        pass


class INotificationReceiver(ABC):
    """Interface for receiving notifications only."""
    
    @abstractmethod
    def receive_notification(self, message: str) -> None:
        """Receive a notification."""
        pass


# Logging Interfaces
class ILogger(ABC):
    """Interface for logging operations only."""
    
    @abstractmethod
    def log_info(self, message: str) -> None:
        """Log info message."""
        pass
    
    @abstractmethod
    def log_error(self, message: str, exception: Optional[Exception] = None) -> None:
        """Log error message."""
        pass
    
    @abstractmethod
    def log_warning(self, message: str) -> None:
        """Log warning message."""
        pass


# Validation Interfaces
class IValidator(ABC):
    """Interface for validation operations only."""
    
    @abstractmethod
    def validate(self, data: Any) -> bool:
        """Validate data."""
        pass
    
    @abstractmethod
    def get_validation_errors(self, data: Any) -> List[str]:
        """Get validation errors."""
        pass


# Factory Interfaces
class IStrategyFactory(ABC):
    """Interface for creating strategies only."""
    
    @abstractmethod
    def create_strategy(self, strategy_type: str, config: Dict[str, Any]) -> Any:
        """Create a strategy instance."""
        pass


class IPortfolioFactory(ABC):
    """Interface for creating portfolios only."""
    
    @abstractmethod
    def create_portfolio(self, config: Dict[str, Any]) -> Any:
        """Create a portfolio instance."""
        pass


# Composite Interfaces (for clients that need multiple capabilities)
class IDataRepository(IDataReader, IDataWriter, IDataQuery):
    """Composite interface for full data repository operations."""
    pass


class IOrderManager(IOrderPlacer, IOrderCanceler, IOrderStatusChecker):
    """Composite interface for full order management operations."""
    pass


class IPortfolioManager(IPositionTracker, ICashManager, IPortfolioCalculator):
    """Composite interface for full portfolio management operations."""
    pass


class IRiskManager(IRiskChecker, IRiskCalculator):
    """Composite interface for full risk management operations."""
    pass


class IPerformanceManager(IPerformanceTracker, IPerformanceAnalyzer):
    """Composite interface for full performance management operations."""
    pass


class IConfigurationManager(IConfigurationReader, IConfigurationWriter):
    """Composite interface for full configuration management operations."""
    pass


class IEventManager(IEventPublisher, IEventSubscriber, IEventHandler):
    """Composite interface for full event management operations."""
    pass


class INotificationManager(INotificationSender, INotificationReceiver):
    """Composite interface for full notification management operations."""
    pass