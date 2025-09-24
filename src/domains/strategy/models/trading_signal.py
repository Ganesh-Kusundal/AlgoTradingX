from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from src.shared.value_objects.identifiers import SignalId, StrategyId, SymbolId
from src.domains.trading.models.order import OrderSide
from src.shared.value_objects.percentage import Percentage
from src.shared.value_objects.order_draft import OrderDraft

@dataclass(frozen=True)
class ValueObject:
    pass

@dataclass(frozen=True)
class SignalContext(ValueObject):
    """Context information for trading signal"""
    market_regime: str = ""
    volatility_regime: str = ""
    additional_info: dict = field(default_factory=dict)

@dataclass(frozen=True)
class TradingSignal(ValueObject):
    """Rich trading signal with complete context"""
    signal_id: SignalId
    strategy_id: StrategyId  
    symbol_id: SymbolId
    side: OrderSide
    confidence: Percentage    # 0.0 to 1.0
    timestamp: datetime
    context: SignalContext    # Additional context for signal
    
    def to_order_draft(self, quantity, price=None) -> OrderDraft:
        """Convert signal to order draft for risk evaluation"""
        return OrderDraft(
            symbol_id=self.symbol_id,
            side=self.side,
            quantity=quantity,
            price=price,
            order_type="MARKET" if price is None else "LIMIT",
            strategy_id=self.strategy_id,
            signal_id=self.signal_id
        )