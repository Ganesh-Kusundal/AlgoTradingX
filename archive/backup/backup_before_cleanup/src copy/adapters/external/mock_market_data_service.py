#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mock Market Data Service Adapter

This module implements market data operations for testing/simulation.
Contains ALL external API simulation logic.

SEPARATION OF CONCERNS:
- This adapter handles ALL external market data API concerns
- Business logic has NO knowledge of external API implementation
- API calls, authentication, rate limiting handled here
"""

import logging
import random
from typing import List, Dict, Optional, Callable
from datetime import datetime, timedelta
from decimal import Decimal

from src.application.ports.market_data_service import (
    MarketDataService, SymbolInfo, ServiceStatus
)
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.market_data.market_data_point import MarketDataPoint, Price as MDPrice, Volume

logger = logging.getLogger(__name__)


class MockMarketDataService(MarketDataService):
    """
    Mock market data service for testing and simulation.
    
    Contains ALL external API simulation logic:
    - Price simulation
    - Data generation
    - Subscription management
    - Rate limiting simulation
    - Service availability simulation
    """
    
    def __init__(self, base_prices: Optional[Dict[str, float]] = None,
                 volatility: float = 0.02,
                 service_available: bool = True):
        """
        Initialize mock market data service.
        
        Args:
            base_prices: Base prices for symbols (for simulation)
            volatility: Price volatility for simulation
            service_available: Whether service should be available
        """
        self.base_prices = base_prices or {
            'AAPL': 150.0,
            'GOOGL': 2500.0,
            'MSFT': 300.0,
            'TSLA': 800.0,
            'AMZN': 3200.0
        }
        self.volatility = volatility
        self.service_available = service_available
        
        # External service state - all API concerns
        self._subscriptions: Dict[str, Dict] = {}
        self._api_calls_count = 0
        self._rate_limit = 1000  # Simulate API rate limit
        self._last_prices: Dict[str, Price] = {}
        
        logger.info(f"Mock market data service initialized with {len(self.base_prices)} symbols")
    
    def get_real_time_price(self, symbol: Symbol) -> Optional[Price]:
        """Get real-time price - simulates external API call."""
        try:
            # Simulate API rate limiting - external service concern
            self._api_calls_count += 1
            if self._api_calls_count > self._rate_limit:
                logger.warning("API rate limit exceeded")
                return None
            
            # Simulate service availability - external service concern
            if not self.service_available:
                logger.warning("Market data service unavailable")
                return None
            
            # Simulate price generation - external API logic
            symbol_str = symbol.value
            if symbol_str not in self.base_prices:
                logger.warning(f"Symbol not found: {symbol_str}")
                return None
            
            # Generate simulated price with volatility
            base_price = self.base_prices[symbol_str]
            price_change = random.gauss(0, self.volatility)
            current_price = base_price * (1 + price_change)
            
            # Update base price for next call (simulate price movement)
            self.base_prices[symbol_str] = current_price
            
            price = Price(value=Decimal(str(round(current_price, 2))))
            self._last_prices[symbol_str] = price
            
            logger.debug(f"Generated price for {symbol_str}: {price.value}")
            return price
            
        except Exception as e:
            logger.error(f"Failed to get real-time price for {symbol.value}: {e}")
            return None
    
    def get_real_time_prices(self, symbols: List[Symbol]) -> Dict[str, Price]:
        """Get real-time prices for multiple symbols - simulates batch API call."""
        prices = {}
        
        for symbol in symbols:
            price = self.get_real_time_price(symbol)
            if price:
                prices[symbol.value] = price
        
        logger.debug(f"Generated prices for {len(prices)} symbols")
        return prices
    
    def get_intraday_data(self, symbol: Symbol, interval: str = "1min") -> List[MarketDataPoint]:
        """Get intraday data - simulates external API call."""
        try:
            # Simulate API call - external service concern
            self._api_calls_count += 1
            if not self.service_available or self._api_calls_count > self._rate_limit:
                return []
            
            symbol_str = symbol.value
            if symbol_str not in self.base_prices:
                return []
            
            # Generate simulated intraday data - external API logic
            data_points = []
            base_price = self.base_prices[symbol_str]
            current_time = datetime.now().replace(second=0, microsecond=0)
            
            # Generate last 100 data points
            for i in range(100):
                timestamp = current_time - timedelta(minutes=i)
                
                # Simulate OHLCV data
                price_change = random.gauss(0, self.volatility / 10)  # Smaller intraday moves
                price = base_price * (1 + price_change)
                
                # Generate OHLCV with some randomness
                open_price = price * (1 + random.gauss(0, 0.001))
                high_price = max(open_price, price) * (1 + abs(random.gauss(0, 0.002)))
                low_price = min(open_price, price) * (1 - abs(random.gauss(0, 0.002)))
                close_price = price
                volume = random.randint(1000, 10000)
                
                data_point = MarketDataPoint(
                    symbol=symbol,
                    timestamp=timestamp,
                    open_price=MDPrice.from_float(round(open_price, 2)),
                    high_price=MDPrice.from_float(round(high_price, 2)),
                    low_price=MDPrice.from_float(round(low_price, 2)),
                    close_price=MDPrice.from_float(round(close_price, 2)),
                    volume=Volume(volume)
                )
                data_points.append(data_point)
            
            # Reverse to chronological order
            data_points.reverse()
            
            logger.debug(f"Generated {len(data_points)} intraday points for {symbol_str}")
            return data_points
            
        except Exception as e:
            logger.error(f"Failed to get intraday data for {symbol.value}: {e}")
            return []
    
    def get_historical_data(self, symbol: Symbol, 
                          start_date: datetime, 
                          end_date: datetime) -> List[MarketDataPoint]:
        """Get historical data - simulates external API call."""
        try:
            # Simulate API call - external service concern
            self._api_calls_count += 1
            if not self.service_available or self._api_calls_count > self._rate_limit:
                return []
            
            symbol_str = symbol.value
            if symbol_str not in self.base_prices:
                return []
            
            # Generate simulated historical data - external API logic
            data_points = []
            base_price = self.base_prices[symbol_str]
            current_date = start_date
            
            while current_date <= end_date:
                # Simulate daily price movement
                price_change = random.gauss(0, self.volatility)
                price = base_price * (1 + price_change)
                
                # Generate OHLCV
                open_price = price * (1 + random.gauss(0, 0.005))
                high_price = max(open_price, price) * (1 + abs(random.gauss(0, 0.01)))
                low_price = min(open_price, price) * (1 - abs(random.gauss(0, 0.01)))
                close_price = price
                volume = random.randint(10000, 100000)
                
                data_point = MarketDataPoint(
                    symbol=symbol,
                    timestamp=current_date,
                    open_price=MDPrice.from_float(round(open_price, 2)),
                    high_price=MDPrice.from_float(round(high_price, 2)),
                    low_price=MDPrice.from_float(round(low_price, 2)),
                    close_price=MDPrice.from_float(round(close_price, 2)),
                    volume=Volume(volume)
                )
                data_points.append(data_point)
                
                # Update base price for next day
                base_price = price
                current_date += timedelta(days=1)
            
            logger.debug(f"Generated {len(data_points)} historical points for {symbol_str}")
            return data_points
            
        except Exception as e:
            logger.error(f"Failed to get historical data for {symbol.value}: {e}")
            return []
    
    def subscribe_to_real_time_data(self, symbols: List[Symbol], 
                                  callback: Callable[[MarketDataPoint], None]) -> str:
        """Subscribe to real-time data - simulates external API subscription."""
        try:
            # Generate subscription ID - external service concern
            import uuid
            subscription_id = str(uuid.uuid4())
            
            # Store subscription - external service state management
            self._subscriptions[subscription_id] = {
                'symbols': symbols,
                'callback': callback,
                'active': True,
                'created_at': datetime.now()
            }
            
            logger.info(f"Created subscription {subscription_id} for {len(symbols)} symbols")
            return subscription_id
            
        except Exception as e:
            logger.error(f"Failed to create subscription: {e}")
            return ""
    
    def unsubscribe_from_real_time_data(self, subscription_id: str) -> bool:
        """Unsubscribe from real-time data - simulates external API call."""
        try:
            if subscription_id in self._subscriptions:
                self._subscriptions[subscription_id]['active'] = False
                del self._subscriptions[subscription_id]
                logger.info(f"Unsubscribed from {subscription_id}")
                return True
            
            logger.warning(f"Subscription not found: {subscription_id}")
            return False
            
        except Exception as e:
            logger.error(f"Failed to unsubscribe {subscription_id}: {e}")
            return False
    
    def get_symbol_info(self, symbol: Symbol) -> Optional[SymbolInfo]:
        """Get symbol info - simulates external API call."""
        try:
            # Simulate API call - external service concern
            self._api_calls_count += 1
            if not self.service_available or self._api_calls_count > self._rate_limit:
                return None
            
            symbol_str = symbol.value
            if symbol_str not in self.base_prices:
                return None
            
            # Generate simulated symbol info - external API data
            symbol_info_map = {
                'AAPL': SymbolInfo(symbol, "Apple Inc.", "NASDAQ", "USD", "Technology", 2500000000000),
                'GOOGL': SymbolInfo(symbol, "Alphabet Inc.", "NASDAQ", "USD", "Technology", 1800000000000),
                'MSFT': SymbolInfo(symbol, "Microsoft Corporation", "NASDAQ", "USD", "Technology", 2200000000000),
                'TSLA': SymbolInfo(symbol, "Tesla Inc.", "NASDAQ", "USD", "Automotive", 800000000000),
                'AMZN': SymbolInfo(symbol, "Amazon.com Inc.", "NASDAQ", "USD", "E-commerce", 1600000000000)
            }
            
            return symbol_info_map.get(symbol_str, 
                SymbolInfo(symbol, f"{symbol_str} Corp", "NYSE", "USD", "Unknown"))
            
        except Exception as e:
            logger.error(f"Failed to get symbol info for {symbol.value}: {e}")
            return None
    
    def search_symbols(self, query: str) -> List[SymbolInfo]:
        """Search symbols - simulates external API call."""
        try:
            # Simulate API call - external service concern
            self._api_calls_count += 1
            if not self.service_available or self._api_calls_count > self._rate_limit:
                return []
            
            # Simple search simulation - external API logic
            results = []
            query_upper = query.upper()
            
            for symbol_str in self.base_prices.keys():
                if query_upper in symbol_str:
                    symbol_info = self.get_symbol_info(Symbol(value=symbol_str))
                    if symbol_info:
                        results.append(symbol_info)
            
            logger.debug(f"Found {len(results)} symbols matching '{query}'")
            return results
            
        except Exception as e:
            logger.error(f"Failed to search symbols for '{query}': {e}")
            return []
    
    def is_service_available(self) -> bool:
        """Check service availability - simulates external service health check."""
        return self.service_available and self._api_calls_count <= self._rate_limit
    
    def get_service_status(self) -> ServiceStatus:
        """Get service status - simulates external service status API."""
        return ServiceStatus(
            is_available=self.is_service_available(),
            last_update=datetime.now(),
            error_message=None if self.is_service_available() else "Service unavailable or rate limited",
            rate_limit_remaining=max(0, self._rate_limit - self._api_calls_count)
        )
    
    def simulate_price_update(self, symbol: Symbol) -> None:
        """Simulate real-time price update - external service simulation."""
        try:
            # Generate new price
            new_price = self.get_real_time_price(symbol)
            if not new_price:
                return
            
            # Notify subscribers - external service callback mechanism
            for subscription_id, subscription in self._subscriptions.items():
                if subscription['active'] and symbol in subscription['symbols']:
                    try:
                        # Create market data point for callback
                        data_point = MarketDataPoint(
                            symbol=symbol,
                            timestamp=datetime.now(),
                            open_price=MDPrice(value=new_price.value),
                            high_price=MDPrice(value=new_price.value),
                            low_price=MDPrice(value=new_price.value),
                            close_price=MDPrice(value=new_price.value),
                            volume=Volume(random.randint(100, 1000))
                        )
                        
                        # Call subscriber callback - external service notification
                        subscription['callback'](data_point)
                        
                    except Exception as e:
                        logger.error(f"Error in subscription callback {subscription_id}: {e}")
            
        except Exception as e:
            logger.error(f"Failed to simulate price update for {symbol.value}: {e}")
    
    def reset_api_limits(self) -> None:
        """Reset API call counter - external service utility."""
        self._api_calls_count = 0
        logger.info("API call counter reset")
    
    def set_service_availability(self, available: bool) -> None:
        """Set service availability - external service simulation control."""
        self.service_available = available
        logger.info(f"Service availability set to: {available}")
    
    def get_api_stats(self) -> Dict[str, any]:
        """Get API usage statistics - external service reporting."""
        return {
            'api_calls_made': self._api_calls_count,
            'rate_limit': self._rate_limit,
            'rate_limit_remaining': max(0, self._rate_limit - self._api_calls_count),
            'active_subscriptions': len([s for s in self._subscriptions.values() if s['active']]),
            'service_available': self.service_available
        }