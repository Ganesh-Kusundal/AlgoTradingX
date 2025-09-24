#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cost and slippage modeling for production trading parity."""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from decimal import Decimal
from enum import Enum

# Domain imports
from src.domain.value_objects import Price, Quantity, Money, TradingSymbol
from src.config.constants import TradingConstants


class SlippageModelType(str, Enum):
    """Slippage model types."""
    FIXED = "fixed"           # Fixed percentage
    VOLUME_BASED = "volume"   # Based on participation rate
    VOLATILITY_BASED = "volatility"  # Based on market volatility
    L2_BASED = "l2"          # Level 2 order book based


class CostModelType(str, Enum):
    """Cost model types."""
    FIXED = "fixed"           # Fixed cost per trade
    PERCENTAGE = "percentage" # Percentage of trade value
    TIERED = "tiered"        # Tiered based on volume
    VENUE_BASED = "venue"    # Different costs per venue


@dataclass(frozen=True)
class SlippageEstimate:
    """Slippage calculation result."""
    price_impact: float  # Percentage price impact
    timing_impact: float  # Additional impact from timing
    total_slippage: float  # Total percentage slippage
    confidence: float  # Confidence in estimate (0-1)


@dataclass(frozen=True)
class CostEstimate:
    """Cost calculation result."""
    commission: Money
    fees: Money
    taxes: Money
    total_cost: Money
    breakdown: Dict[str, Any] = field(default_factory=dict)


class SlippageModel(ABC):
    """Abstract base for slippage modeling."""

    @abstractmethod
    def calculate_slippage(
        self,
        symbol: TradingSymbol,
        quantity: Quantity,
        participation_rate: float,  # % of average daily volume
        market_data: Dict[str, Any]
    ) -> SlippageEstimate:
        """Calculate expected slippage for a trade."""
        pass


class CostModel(ABC):
    """Abstract base for cost modeling."""

    @abstractmethod
    def calculate_costs(
        self,
        symbol: TradingSymbol,
        quantity: Quantity,
        price: Price,
        order_type: str,
        venue: str = "NSE"
    ) -> CostEstimate:
        """Calculate all costs for a trade."""
        pass


class FixedSlippageModel(SlippageModel):
    """Fixed percentage slippage model."""

    def __init__(self, slippage_pct: float = 0.001):  # 0.1%
        self.slippage_pct = slippage_pct

    def calculate_slippage(
        self,
        symbol: TradingSymbol,
        quantity: Quantity,
        participation_rate: float,
        market_data: Dict[str, Any]
    ) -> SlippageEstimate:
        """Calculate fixed slippage."""
        return SlippageEstimate(
            price_impact=self.slippage_pct,
            timing_impact=0.0,
            total_slippage=self.slippage_pct,
            confidence=0.8
        )


class VolumeBasedSlippageModel(SlippageModel):
    """Slippage based on volume participation."""

    def __init__(self, base_slippage: float = 0.0005, max_participation: float = 0.15):
        self.base_slippage = base_slippage  # Base slippage for small trades
        self.max_participation = max_participation  # Max ADV participation

    def calculate_slippage(
        self,
        symbol: TradingSymbol,
        quantity: Quantity,
        participation_rate: float,
        market_data: Dict[str, Any]
    ) -> SlippageEstimate:
        """Calculate volume-based slippage."""
        # Linear scaling with participation rate
        if participation_rate <= self.max_participation:
            price_impact = self.base_slippage * (participation_rate / 0.01)  # Scale with participation
        else:
            # Exponential penalty for high participation
            excess_ratio = participation_rate / self.max_participation
            price_impact = self.base_slippage * excess_ratio ** 2

        return SlippageEstimate(
            price_impact=price_impact,
            timing_impact=price_impact * 0.1,  # Small timing component
            total_slippage=price_impact * 1.1,
            confidence=0.9 if participation_rate <= 0.05 else 0.7
        )


class VolatilityBasedSlippageModel(SlippageModel):
    """Slippage based on market volatility."""

    def __init__(self, volatility_window: int = 20):
        self.volatility_window = volatility_window

    def calculate_slippage(
        self,
        symbol: TradingSymbol,
        quantity: Quantity,
        participation_rate: float,
        market_data: Dict[str, Any]
    ) -> SlippageEstimate:
        """Calculate volatility-based slippage."""
        # Get recent volatility from market data
        volatility = market_data.get('volatility', 0.02)  # Default 2%

        # Slippage scales with volatility and participation
        base_impact = volatility * participation_rate
        price_impact = min(base_impact, 0.05)  # Cap at 5%

        return SlippageEstimate(
            price_impact=price_impact,
            timing_impact=price_impact * 0.2,
            total_slippage=price_impact * 1.2,
            confidence=0.85
        )


class L2SlippageModel(SlippageModel):
    """Level 2 order book based slippage model."""

    def calculate_slippage(
        self,
        symbol: TradingSymbol,
        quantity: Quantity,
        participation_rate: float,
        market_data: Dict[str, Any]
    ) -> SlippageEstimate:
        """Calculate L2-based slippage."""
        # This would use order book depth data
        # For now, simplified implementation
        l2_data = market_data.get('order_book', {})

        if not l2_data:
            # Fallback to volume-based model
            volume_model = VolumeBasedSlippageModel()
            return volume_model.calculate_slippage(symbol, quantity, participation_rate, market_data)

        # Calculate slippage based on order book depth
        bid_depth = l2_data.get('bid_depth', 0)
        ask_depth = l2_data.get('ask_depth', 0)

        if participation_rate < 0.01:  # Very small participation
            price_impact = 0.0001  # Minimal impact
        else:
            # Calculate impact based on depth required
            depth_ratio = participation_rate / 0.01  # Normalize to 1%
            price_impact = min(depth_ratio * 0.001, 0.02)  # Scale and cap

        return SlippageEstimate(
            price_impact=price_impact,
            timing_impact=price_impact * 0.15,
            total_slippage=price_impact * 1.15,
            confidence=0.95  # High confidence with L2 data
        )


class FixedCostModel(CostModel):
    """Fixed cost per trade."""

    def __init__(self, cost_per_trade: float = 10.0, currency: str = "INR"):
        self.cost_per_trade = Money(Decimal(str(cost_per_trade)), currency)

    def calculate_costs(
        self,
        symbol: TradingSymbol,
        quantity: Quantity,
        price: Price,
        order_type: str,
        venue: str = "NSE"
    ) -> CostEstimate:
        """Calculate fixed costs."""
        total_cost = self.cost_per_trade

        return CostEstimate(
            commission=Money(0, "INR"),
            fees=self.cost_per_trade,
            taxes=Money(0, "INR"),
            total_cost=total_cost,
            breakdown={"type": "fixed", "cost_per_trade": float(self.cost_per_trade.amount)}
        )


class PercentageCostModel(CostModel):
    """Percentage-based cost model."""

    def __init__(self, commission_rate: float = 0.003, currency: str = "INR"):
        self.commission_rate = commission_rate  # 0.3%
        self.currency = currency

    def calculate_costs(
        self,
        symbol: TradingSymbol,
        quantity: Quantity,
        price: Price,
        order_type: str,
        venue: str = "NSE"
    ) -> CostEstimate:
        """Calculate percentage-based costs."""
        trade_value = float(price.value) * quantity.value
        commission = Money(Decimal(str(trade_value * self.commission_rate)), self.currency)

        # Add exchange fees (simplified)
        exchange_fee = Money(Decimal(str(trade_value * 0.0001)), self.currency)  # 0.01%

        total_cost = commission + exchange_fee

        return CostEstimate(
            commission=commission,
            fees=exchange_fee,
            taxes=Money(0, self.currency),
            total_cost=total_cost,
            breakdown={
                "type": "percentage",
                "commission_rate": self.commission_rate,
                "trade_value": trade_value
            }
        )


class TieredCostModel(CostModel):
    """Tiered cost model based on volume."""

    def __init__(self, tiers: List[Dict[str, float]], currency: str = "INR"):
        self.tiers = tiers  # [{"min_volume": 0, "rate": 0.003}, ...]
        self.currency = currency

    def calculate_costs(
        self,
        symbol: TradingSymbol,
        quantity: Quantity,
        price: Price,
        order_type: str,
        venue: str = "NSE"
    ) -> CostEstimate:
        """Calculate tiered costs."""
        trade_value = float(price.value) * quantity.value

        # Find applicable tier
        applicable_rate = 0.003  # Default
        for tier in self.tiers:
            if quantity.value >= tier["min_volume"]:
                applicable_rate = tier["rate"]

        commission = Money(Decimal(str(trade_value * applicable_rate)), self.currency)
        exchange_fee = Money(Decimal(str(trade_value * 0.0001)), self.currency)

        total_cost = commission + exchange_fee

        return CostEstimate(
            commission=commission,
            fees=exchange_fee,
            taxes=Money(0, self.currency),
            total_cost=total_cost,
            breakdown={
                "type": "tiered",
                "applicable_rate": applicable_rate,
                "trade_value": trade_value,
                "tier": next(t for t in self.tiers if quantity.value >= t["min_volume"])
            }
        )


class FillSimulator:
    """Simulates order fills with realistic market behavior."""

    def __init__(self, slippage_model: SlippageModel, cost_model: CostModel):
        self.slippage_model = slippage_model
        self.cost_model = cost_model

    def simulate_fill(
        self,
        order: Dict[str, Any],
        market_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Simulate order fill with slippage and costs."""

        # Calculate slippage
        slippage = self.slippage_model.calculate_slippage(
            order['symbol'],
            order['quantity'],
            order.get('participation_rate', 0.01),
            market_data
        )

        # Calculate execution price with slippage
        base_price = market_data.get('last_price', order['price'])
        execution_price = base_price * (1 + slippage.total_slippage)

        # Determine fill quantity (partial fills possible)
        fill_quantity = self._calculate_fill_quantity(order, market_data)

        # Calculate costs
        cost_estimate = self.cost_model.calculate_costs(
            order['symbol'],
            fill_quantity,
            Price(execution_price),
            order['order_type']
        )

        return {
            'order_id': order['order_id'],
            'symbol': order['symbol'],
            'side': order['side'],
            'quantity': fill_quantity,
            'price': Price(execution_price),
            'timestamp': market_data.get('timestamp'),
            'slippage': slippage.total_slippage,
            'costs': cost_estimate,
            'fill_type': 'partial' if fill_quantity.value < order['quantity'].value else 'full'
        }

    def _calculate_fill_quantity(self, order: Dict[str, Any], market_data: Dict[str, Any]) -> Quantity:
        """Calculate how much of the order gets filled."""
        # Simplified: assume full fill for market orders
        if order['order_type'] == 'MARKET':
            return order['quantity']

        # For limit orders, check if price is achievable
        if order['order_type'] == 'LIMIT':
            if order['side'] == 'BUY' and order['price'] >= market_data.get('ask_price', order['price']):
                return order['quantity']
            elif order['side'] == 'SELL' and order['price'] <= market_data.get('bid_price', order['price']):
                return order['quantity']

        # Partial or no fill
        return Quantity(0)


class MicrostructureModel:
    """Models market microstructure effects."""

    def __init__(self):
        self.price_impact_model = VolumeBasedSlippageModel()
        self.latency_model = self._create_latency_model()

    def _create_latency_model(self) -> Dict[str, float]:
        """Create latency model for different order types."""
        return {
            'decision_latency': 0.001,    # 1ms decision time
            'network_latency': 0.005,     # 5ms network time
            'broker_processing': 0.002,   # 2ms broker processing
            'exchange_matching': 0.001,   # 1ms exchange matching
        }

    def calculate_market_impact(
        self,
        symbol: TradingSymbol,
        quantity: Quantity,
        side: str,
        market_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Calculate market impact of a trade."""

        # Participation rate calculation
        avg_volume = market_data.get('average_daily_volume', 1000000)
        participation_rate = quantity.value / avg_volume

        # Calculate slippage
        slippage = self.price_impact_model.calculate_slippage(
            symbol, quantity, participation_rate, market_data
        )

        # Calculate latency impact
        total_latency = sum(self.latency_model.values())
        latency_impact = total_latency * 0.1  # Simplified

        return {
            'slippage': slippage,
            'latency_impact': latency_impact,
            'total_impact': slippage.total_slippage + latency_impact,
            'participation_rate': participation_rate
        }


# Example configuration for Indian markets
def create_indian_market_cost_model() -> CostModel:
    """Create cost model for Indian equity markets."""
    tiers = [
        {"min_volume": 0, "rate": 0.0035},      # Up to 1L shares: 0.35%
        {"min_volume": 100000, "rate": 0.0030},  # 1L-5L: 0.30%
        {"min_volume": 500000, "rate": 0.0025},  # Above 5L: 0.25%
    ]

    return TieredCostModel(tiers, "INR")


def create_indian_market_slippage_model() -> SlippageModel:
    """Create slippage model for Indian equity markets."""
    return VolumeBasedSlippageModel(base_slippage=0.0005, max_participation=0.15)


# Example usage
if __name__ == "__main__":
    from src.domain.value_objects import TradingSymbol, Price, Quantity
    from decimal import Decimal

    # Create models
    slippage_model = create_indian_market_slippage_model()
    cost_model = create_indian_market_cost_model()
    fill_simulator = FillSimulator(slippage_model, cost_model)

    # Sample order
    order = {
        'order_id': '12345',
        'symbol': TradingSymbol('AXISBANK'),
        'quantity': Quantity(1000),
        'side': 'BUY',
        'order_type': 'MARKET',
        'price': Price(Decimal('1100.0')),
        'participation_rate': 0.02
    }

    # Market data
    market_data = {
        'last_price': 1100.0,
        'average_daily_volume': 50000,
        'volatility': 0.02,
        'timestamp': None
    }

    # Simulate fill
    fill = fill_simulator.simulate_fill(order, market_data)

    print("Fill Simulation Results:")
    print(f"  Execution Price: ₹{fill['price']}")
    print(f"  Slippage: {fill['slippage']*100:.3f}%")
    print(f"  Total Cost: {fill['costs'].total_cost}")
    print(f"  Fill Type: {fill['fill_type']}")

    # Microstructure analysis
    microstructure = MicrostructureModel()
    impact = microstructure.calculate_market_impact(
        TradingSymbol('AXISBANK'),
        Quantity(1000),
        'BUY',
        market_data
    )

    print("\nMicrostructure Analysis:")
    print(f"  Participation Rate: {impact['participation_rate']*100:.1f}%")
    print(f"  Total Market Impact: {impact['total_impact']*100:.3f}%")
