from dataclasses import dataclass
from datetime import datetime
from src.shared.value_objects.identifiers import SymbolId
from src.domains.market_data.models.session_calendar import SessionCalendar
from src.shared.value_objects.price import Price
from src.shared.value_objects.quantity import Quantity
from decimal import Decimal

class TradingStatus:
    ACTIVE = "ACTIVE"
    HALTED = "HALTED"
    SUSPENDED = "SUSPENDED"

@dataclass
class AggregateRoot:
    pass

@dataclass
class Symbol(AggregateRoot):
    symbol_id: SymbolId
    exchange_symbol: str     # "RELIANCE-EQ"
    lot_size: int           # 1 for equity, varies for F&O
    tick_size: Decimal      # 0.05 for most stocks
    trading_status: str
    session_calendar: SessionCalendar
    
    def validate_price(self, price: Price) -> bool:
        """Price must be multiple of tick_size"""
        remainder = price.value % self.tick_size
        return remainder == 0
    
    def validate_quantity(self, qty: Quantity) -> bool:
        """Quantity must be multiple of lot_size"""
        return qty.value % self.lot_size == 0
        
    def is_trading_session(self, timestamp: datetime) -> bool:
        """Check if timestamp falls within trading session"""
        return self.session_calendar.is_trading_time(timestamp)