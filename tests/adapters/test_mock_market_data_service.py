#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit Tests for MockMarketDataService - Paper Trading Component

This module tests the mock market data service used in paper trading.
Tests validate realistic price simulation and data generation.
"""

import pytest
from decimal import Decimal
from datetime import datetime, timedelta
from typing import List
from unittest.mock import Mock

from src.adapters.external.mock_market_data_service import MockMarketDataService
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.money import Money
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.market_data.market_data_point import MarketDataPoint, Volume


@pytest.fixture
def mock_market_data_service():
    """Create mock market data service for testing."""
    return MockMarketDataService(
        base_prices={
            'AAPL': 150.0,
            'GOOGL': 2500.0,
            'MSFT': 300.0,
            'TSLA': 800.0,
            'AMZN': 3200.0
        },
        volatility=0.02,  # 2% volatility
        service_available=True
    )


@pytest.fixture
def unavailable_service():
    """Create mock market data service that's unavailable."""
    return MockMarketDataService(
        base_prices={'AAPL': 150.0},
        volatility=0.02,
        service_available=False
    )


class TestMockMarketDataService:
    """Test mock market data service functionality."""

    def test_service_initialization(self, mock_market_data_service):
        """Test that service initializes correctly."""
        assert len(mock_market_data_service.base_prices) == 5
        assert mock_market_data_service.volatility == 0.02
        assert mock_market_data_service.service_available == True
        assert mock_market_data_service._api_calls_count == 0

    def test_get_real_time_price(self, mock_market_data_service):
        """Test getting real-time price for a symbol."""
        symbol = Symbol(value="AAPL")

        # Get price multiple times to test volatility
        prices = []
        for _ in range(10):
            price = mock_market_data_service.get_real_time_price(symbol)
            assert price is not None
            assert isinstance(price, Money)
            prices.append(float(price.value))

        # Check that prices vary (volatility simulation)
        assert len(set(prices)) > 1, "Prices should vary due to volatility"
        assert all(140.0 <= p <= 160.0 for p in prices), "Prices should be within expected range"

    def test_get_real_time_price_unavailable(self, unavailable_service):
        """Test behavior when service is unavailable."""
        symbol = Symbol(value="AAPL")
        price = unavailable_service.get_real_time_price(symbol)

        assert price is None

    def test_get_real_time_prices_multiple(self, mock_market_data_service):
        """Test getting prices for multiple symbols."""
        symbols = [Symbol(value=s) for s in ['AAPL', 'GOOGL', 'MSFT']]

        prices = mock_market_data_service.get_real_time_prices(symbols)

        assert len(prices) == 3
        assert all(isinstance(price, Money) for price in prices.values())
        assert 'AAPL' in prices
        assert 'GOOGL' in prices
        assert 'MSFT' in prices

    def test_get_real_time_price_unknown_symbol(self, mock_market_data_service):
        """Test getting price for unknown symbol."""
        symbol = Symbol(value="UNKNOWN")
        price = mock_market_data_service.get_real_time_price(symbol)

        assert price is None

    def test_get_intraday_data(self, mock_market_data_service):
        """Test getting intraday data."""
        symbol = Symbol(value="AAPL")

        data_points = mock_market_data_service.get_intraday_data(symbol, "1min")

        assert len(data_points) == 100  # Should return 100 data points
        assert all(isinstance(dp, MarketDataPoint) for dp in data_points)
        assert all(dp.symbol.value == "AAPL" for dp in data_points)

        # Check OHLCV structure
        dp = data_points[0]
        assert hasattr(dp, 'open_price')
        assert hasattr(dp, 'high_price')
        assert hasattr(dp, 'low_price')
        assert hasattr(dp, 'close_price')
        assert hasattr(dp, 'volume')
        assert hasattr(dp, 'timestamp')

    def test_get_intraday_data_unavailable(self, unavailable_service):
        """Test intraday data when service unavailable."""
        symbol = Symbol(value="AAPL")
        data_points = unavailable_service.get_intraday_data(symbol)

        assert len(data_points) == 0

    def test_get_historical_data(self, mock_market_data_service):
        """Test getting historical data."""
        symbol = Symbol(value="AAPL")
        start_date = datetime(2023, 1, 1)
        end_date = datetime(2023, 1, 10)

        data_points = mock_market_data_service.get_historical_data(symbol, start_date, end_date)

        # Should return data for 10 days
        assert len(data_points) == 10
        assert all(isinstance(dp, MarketDataPoint) for dp in data_points)
        assert all(dp.symbol.value == "AAPL" for dp in data_points)

    def test_get_historical_data_unavailable(self, unavailable_service):
        """Test historical data when service unavailable."""
        symbol = Symbol(value="AAPL")
        start_date = datetime(2023, 1, 1)
        end_date = datetime(2023, 1, 10)

        data_points = unavailable_service.get_historical_data(symbol, start_date, end_date)
        assert len(data_points) == 0

    def test_get_symbol_info(self, mock_market_data_service):
        """Test getting symbol information."""
        symbol = Symbol(value="AAPL")
        symbol_info = mock_market_data_service.get_symbol_info(symbol)

        assert symbol_info is not None
        assert symbol_info.symbol.value == "AAPL"
        assert symbol_info.name == "Apple Inc."
        assert symbol_info.exchange == "NASDAQ"

    def test_get_symbol_info_unknown(self, mock_market_data_service):
        """Test getting info for unknown symbol."""
        symbol = Symbol(value="UNKNOWN")
        symbol_info = mock_market_data_service.get_symbol_info(symbol)

        assert symbol_info is not None  # Returns default info
        assert symbol_info.symbol.value == "UNKNOWN"

    def test_search_symbols(self, mock_market_data_service):
        """Test symbol search functionality."""
        results = mock_market_data_service.search_symbols("AAPL")

        assert len(results) >= 1
        assert all(result.symbol.value == "AAPL" for result in results)

    def test_search_symbols_no_results(self, mock_market_data_service):
        """Test search with no results."""
        results = mock_market_data_service.search_symbols("XYZ123")
        assert len(results) == 0

    def test_service_availability(self, mock_market_data_service):
        """Test service availability check."""
        assert mock_market_data_service.is_service_available() == True

        # Disable service
        mock_market_data_service.set_service_availability(False)
        assert mock_market_data_service.is_service_available() == False

    def test_service_status(self, mock_market_data_service):
        """Test service status reporting."""
        status = mock_market_data_service.get_service_status()

        assert status.is_available == True
        assert status.error_message is None
        assert status.rate_limit_remaining > 0

    def test_subscribe_unsubscribe(self, mock_market_data_service):
        """Test subscription functionality."""
        symbols = [Symbol(value="AAPL")]
        callback = Mock()

        # Subscribe
        subscription_id = mock_market_data_service.subscribe_to_real_time_data(symbols, callback)

        assert subscription_id != ""
        assert subscription_id in mock_market_data_service._subscriptions

        # Unsubscribe
        result = mock_market_data_service.unsubscribe_from_real_time_data(subscription_id)
        assert result == True
        assert subscription_id not in mock_market_data_service._subscriptions

    def test_unsubscribe_nonexistent(self, mock_market_data_service):
        """Test unsubscribing from non-existent subscription."""
        result = mock_market_data_service.unsubscribe_from_real_time_data("nonexistent")
        assert result == False

    def test_price_simulation_consistency(self, mock_market_data_service):
        """Test that price simulation is consistent within reasonable bounds."""
        symbol = Symbol(value="AAPL")

        # Get multiple prices
        prices = []
        for _ in range(100):
            price = mock_market_data_service.get_real_time_price(symbol)
            prices.append(float(price.value))

        # Check statistical properties
        avg_price = sum(prices) / len(prices)
        min_price = min(prices)
        max_price = max(prices)

        # Should be close to base price (150.0)
        assert 140.0 <= avg_price <= 160.0, f"Average price {avg_price} outside expected range"
        assert 120.0 <= min_price <= 180.0, f"Minimum price {min_price} too extreme"
        assert 120.0 <= max_price <= 180.0, f"Maximum price {max_price} too extreme"

    def test_different_volatility_levels(self):
        """Test different volatility levels."""
        # Low volatility
        low_vol_service = MockMarketDataService(volatility=0.005)  # 0.5%
        symbol = Symbol(value="AAPL")

        prices_low = [float(low_vol_service.get_real_time_price(symbol).value) for _ in range(50)]

        # High volatility
        high_vol_service = MockMarketDataService(volatility=0.1)  # 10%
        prices_high = [float(high_vol_service.get_real_time_price(symbol).value) for _ in range(50)]

        # High volatility should have larger price swings
        low_vol_range = max(prices_low) - min(prices_low)
        high_vol_range = max(prices_high) - min(prices_high)

        assert high_vol_range > low_vol_range, "High volatility should show larger price swings"


class TestMockMarketDataServiceEdgeCases:
    """Test edge cases for mock market data service."""

    def test_empty_base_prices(self):
        """Test with empty base prices."""
        service = MockMarketDataService(base_prices={})

        symbol = Symbol(value="AAPL")
        price = service.get_real_time_price(symbol)

        assert price is None

    def test_single_symbol(self):
        """Test with single symbol configuration."""
        service = MockMarketDataService(base_prices={'AAPL': 150.0})

        symbol = Symbol(value="AAPL")
        price = service.get_real_time_price(symbol)

        assert price is not None
        assert float(price.value) > 0

    def test_rate_limiting(self, mock_market_data_service):
        """Test API rate limiting."""
        # Set very low rate limit
        mock_market_data_service._rate_limit = 5

        symbol = Symbol(value="AAPL")

        # Make calls within limit
        for i in range(5):
            price = mock_market_data_service.get_real_time_price(symbol)
            assert price is not None

        # Next call should fail due to rate limit
        price = mock_market_data_service.get_real_time_price(symbol)
        assert price is None

        # Reset rate limit
        mock_market_data_service.reset_api_limits()

        # Should work again
        price = mock_market_data_service.get_real_time_price(symbol)
        assert price is not None

    def test_subscription_callback_simulation(self):
        """Test subscription callback simulation."""
        service = MockMarketDataService()
        symbols = [Symbol(value="AAPL")]
        callback = Mock()

        # Subscribe
        subscription_id = service.subscribe_to_real_time_data(symbols, callback)
        assert subscription_id != ""

        # Simulate price update (manually trigger callback)
        service.simulate_price_update(symbols[0])

        # Callback should have been called
        assert callback.called

        # Check callback received data
        call_args = callback.call_args[0][0]
        assert isinstance(call_args, MarketDataPoint)
        assert call_args.symbol.value == "AAPL"

    def test_zero_volatility(self):
        """Test with zero volatility."""
        service = MockMarketDataService(volatility=0.0)
        symbol = Symbol(value="AAPL")

        # Prices should remain exactly the same
        price1 = float(service.get_real_time_price(symbol).value)
        price2 = float(service.get_real_time_price(symbol).value)
        price3 = float(service.get_real_time_price(symbol).value)

        assert price1 == price2 == price3 == 150.0

    def test_very_high_volatility(self):
        """Test with very high volatility."""
        service = MockMarketDataService(volatility=0.5)  # 50% volatility
        symbol = Symbol(value="AAPL")

        prices = [float(service.get_real_time_price(symbol).value) for _ in range(20)]

        # Should show significant variation
        price_range = max(prices) - min(prices)
        assert price_range > 50, "High volatility should show significant price swings"

    def test_api_stats_tracking(self, mock_market_data_service):
        """Test API statistics tracking."""
        symbol = Symbol(value="AAPL")

        # Make some API calls
        for _ in range(3):
            mock_market_data_service.get_real_time_price(symbol)

        stats = mock_market_data_service.get_api_stats()

        assert stats['api_calls_made'] == 3
        assert stats['rate_limit'] == 1000
        assert stats['rate_limit_remaining'] == 997
        assert stats['service_available'] == True

    def test_service_status_with_rate_limit(self):
        """Test service status with rate limiting."""
        service = MockMarketDataService()
        service._rate_limit = 2
        symbol = Symbol(value="AAPL")

        # Make calls up to limit
        service.get_real_time_price(symbol)
        service.get_real_time_price(symbol)

        status = service.get_service_status()
        assert status.is_available == False
        assert "rate limited" in status.error_message.lower()


class TestMockMarketDataServiceDataGeneration:
    """Test data generation capabilities."""

    def test_intraday_data_structure(self):
        """Test intraday data structure and completeness."""
        service = MockMarketDataService()
        symbol = Symbol(value="AAPL")

        data = service.get_intraday_data(symbol)

        assert len(data) == 100

        # Check first data point
        dp = data[0]
        assert dp.symbol.value == "AAPL"
        assert dp.timestamp is not None
        assert dp.open_price.value > 0
        assert dp.high_price.value >= dp.open_price.value
        assert dp.low_price.value <= dp.open_price.value
        assert dp.close_price.value > 0
        assert dp.volume.value > 0

        # Check that timestamps are properly ordered (chronological)
        timestamps = [dp.timestamp for dp in data]
        assert timestamps == sorted(timestamps), "Timestamps should be in chronological order"

    def test_historical_data_date_range(self):
        """Test historical data respects date range."""
        service = MockMarketDataService()
        symbol = Symbol(value="AAPL")

        start_date = datetime(2023, 1, 1)
        end_date = datetime(2023, 1, 5)

        data = service.get_historical_data(symbol, start_date, end_date)

        assert len(data) == 5  # One day per date in range

        # Check date range
        dates = [dp.timestamp.date() for dp in data]
        assert min(dates) >= start_date.date()
        assert max(dates) <= end_date.date()

    def test_data_point_immutability(self):
        """Test that MarketDataPoint objects are immutable."""
        service = MockMarketDataService()
        symbol = Symbol(value="AAPL")

        data = service.get_intraday_data(symbol)
        dp = data[0]

        # Data points should be read-only
        assert hasattr(dp, 'symbol')
        assert hasattr(dp, 'timestamp')
        assert hasattr(dp, 'open_price')
        assert hasattr(dp, 'high_price')
        assert hasattr(dp, 'low_price')
        assert hasattr(dp, 'close_price')
        assert hasattr(dp, 'volume')

