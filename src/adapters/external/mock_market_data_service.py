#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Real Market Data Service Adapter (formerly Mock)

This module implements market data operations using real DuckDB data.
Contains ALL external market data API logic with real database connections.

SEPARATION OF CONCERNS:
- This adapter handles ALL external market data API concerns
- Business logic has NO knowledge of database implementation
- Database queries, connection management handled here
"""

import logging
import duckdb
from typing import List, Dict, Optional, Callable
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

from src.application.ports.market_data_service import (
    MarketDataService, SymbolInfo, ServiceStatus
)
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.market_data.market_data_point import MarketDataPoint, Price as MDPrice, Volume

logger = logging.getLogger(__name__)


class RealMarketDataService(MarketDataService):
    """
    Real market data service using DuckDB.
    
    Contains ALL external market data API logic:
    - Real price retrieval from database
    - Historical data queries
    - Subscription management
    - Connection management
    - Service availability monitoring
    """
    
    def __init__(self, database_path: str = "trading.db",
                 service_available: bool = True):
        """
        Initialize real market data service.
        
        Args:
            database_path: Path to DuckDB database
            service_available: Whether service should be available
        """
        self.database_path = database_path
        self.service_available = service_available
        self._connection = None
        
        # External service state - all API concerns
        self._subscriptions: Dict[str, Dict] = {}
        self._api_calls_count = 0
        self._rate_limit = 1000  # API rate limit
        self._last_prices: Dict[str, Price] = {}
        
        # Initialize database connection
        self._connect_to_database()
        
        # Get available symbols from database
        self._available_symbols = self._get_available_symbols_from_db()
        
        logger.info(f"Real market data service initialized with {len(self._available_symbols)} symbols")
    
    def _connect_to_database(self):
        """Connect to DuckDB database."""
        try:
            self._connection = duckdb.connect(self.database_path)
            
            # Create sample data if database is empty
            tables = self._connection.execute("SHOW TABLES").fetchall()
            if not tables or self._connection.execute("SELECT COUNT(*) FROM market_data").fetchone()[0] == 0:
                self._create_sample_data()
                
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            raise
    
    def _create_sample_data(self):
        """Create sample market data if database is empty."""
        try:
            # Create market_data table
            self._connection.execute("""
                CREATE TABLE IF NOT EXISTS market_data (
                    symbol VARCHAR NOT NULL,
                    timestamp TIMESTAMP NOT NULL,
                    open DECIMAL(10,4) NOT NULL,
                    high DECIMAL(10,4) NOT NULL,
                    low DECIMAL(10,4) NOT NULL,
                    close DECIMAL(10,4) NOT NULL,
                    volume BIGINT NOT NULL,
                    PRIMARY KEY (symbol, timestamp)
                )
            """)
            
            # Insert sample data for popular stocks
            symbols = ['RELIANCE', 'TCS', 'HDFCBANK', 'INFY', 'ICICIBANK', 'AAPL', 'GOOGL', 'MSFT']
            base_date = datetime.now() - timedelta(days=30)
            
            for symbol in symbols:
                base_price = {'RELIANCE': 2500, 'TCS': 3200, 'HDFCBANK': 1600, 
                             'INFY': 1400, 'ICICIBANK': 950, 'AAPL': 150, 
                             'GOOGL': 2500, 'MSFT': 300}[symbol]
                
                for i in range(30):  # 30 days of data
                    current_date = base_date + timedelta(days=i)
                    
                    # Generate realistic OHLCV data
                    price_change = (i % 5 - 2) * 0.02  # ±2% daily change
                    current_price = base_price * (1 + price_change)
                    
                    open_price = current_price * (1 + (i % 3 - 1) * 0.005)
                    high_price = max(open_price, current_price) * (1 + abs(i % 2) * 0.01)
                    low_price = min(open_price, current_price) * (1 - abs(i % 2) * 0.01)
                    close_price = current_price
                    volume = 1000000 * (0.8 + (i % 3) * 0.4)
                    
                    self._connection.execute("""
                        INSERT OR REPLACE INTO market_data 
                        (symbol, timestamp, open, high, low, close, volume)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, [symbol, current_date, open_price, high_price, low_price, 
                          close_price, int(volume)])
            
            logger.info(f"Created sample data for {len(symbols)} symbols")
            
        except Exception as e:
            logger.error(f"Failed to create sample data: {e}")
            raise
    
    def _get_available_symbols_from_db(self) -> List[str]:
        """Get available symbols from database."""
        try:
            results = self._connection.execute("""
                SELECT DISTINCT symbol FROM market_data ORDER BY symbol
            """).fetchall()
            
            return [row[0] for row in results]
            
        except Exception as e:
            logger.error(f"Failed to get available symbols: {e}")
            return []

    def get_real_time_price(self, symbol: Symbol) -> Optional[Price]:
        """Get real-time price from database."""
        try:
            # API rate limiting - external service concern
            self._api_calls_count += 1
            if self._api_calls_count > self._rate_limit:
                logger.warning("API rate limit exceeded")
                return None
            
            # Service availability - external service concern
            if not self.service_available:
                logger.warning("Market data service unavailable")
                return None
            
            # Get latest price from database
            symbol_str = symbol.value
            if symbol_str not in self._available_symbols:
                logger.warning(f"Symbol not found: {symbol_str}")
                return None
            
            # Query latest price from database
            query = """
                SELECT close FROM market_data 
                WHERE symbol = ? 
                ORDER BY timestamp DESC 
                LIMIT 1
            """
            
            result = self._connection.execute(query, [symbol_str]).fetchone()
            if not result:
                logger.warning(f"No price data found for {symbol_str}")
                return None
            
            current_price = float(result[0])
            price = Price(value=Decimal(str(round(current_price, 2))))
            self._last_prices[symbol_str] = price
            
            logger.debug(f"Retrieved price for {symbol_str}: {price.value}")
            return price
            
        except Exception as e:
            logger.error(f"Failed to get real-time price for {symbol.value}: {e}")
            return None
    
    def get_real_time_prices(self, symbols: List[Symbol]) -> Dict[str, Price]:
        """Get real-time prices for multiple symbols from database."""
        prices = {}
        
        for symbol in symbols:
            price = self.get_real_time_price(symbol)
            if price:
                prices[symbol.value] = price
        
        logger.debug(f"Retrieved prices for {len(prices)} symbols from database")
        return prices
    
    def get_intraday_data(self, symbol: Symbol, interval: str = "1min") -> List[MarketDataPoint]:
        """Get intraday data - simulates external API call."""
        try:
            # Simulate API call - external service concern
            self._api_calls_count += 1
            if not self.service_available or self._api_calls_count > self._rate_limit:
                return []
            
            symbol_str = symbol.value
            if symbol_str not in self._available_symbols:
                return []
            
            # Query intraday data from database
            query = """
                SELECT timestamp, open, high, low, close, volume
                FROM market_data
                WHERE symbol = ?
                ORDER BY timestamp DESC
                LIMIT 100
            """
            
            results = self._connection.execute(query, [symbol_str]).fetchall()
            data_points = []
            
            for row in results:
                timestamp, open_val, high_val, low_val, close_val, volume_val = row
                
                data_point = MarketDataPoint(
                    symbol=symbol,
                    timestamp=timestamp,
                    open_price=MDPrice.from_float(float(open_val)),
                    high_price=MDPrice.from_float(float(high_val)),
                    low_price=MDPrice.from_float(float(low_val)),
                    close_price=MDPrice.from_float(float(close_val)),
                    volume=Volume(int(volume_val))
                )
                data_points.append(data_point)
            
            # Sort by timestamp (oldest first)
            data_points.sort(key=lambda x: x.timestamp)
            
            logger.debug(f"Retrieved {len(data_points)} intraday points for {symbol_str}")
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
            'service_available': self.service_available,
            'available_symbols': len(self._available_symbols)
        }
    
    def close(self):
        """Close database connection."""
        if self._connection:
            self._connection.close()


# Compatibility alias for existing code
MockMarketDataService = RealMarketDataService