#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Data Processor - Single Responsibility: Data processing only
Extracted from unified_engine.py god class
"""

import logging
from typing import Iterator, Dict, Any, Optional
from datetime import datetime

from src.domain.value_objects import TradingSymbol, Timestamp
from src.infrastructure.adapters.engine_core import EngineConfig, DataProcessor
from src.infrastructure.adapters.unified_data_gateway import DataGateway, MarketDataPoint

logger = logging.getLogger(__name__)


class TradingDataProcessor(DataProcessor):
    """
    SINGLE RESPONSIBILITY: Data processing only.
    
    This class ONLY handles:
    - Data loading and iteration
    - Data validation and cleaning
    - Data transformation for strategies
    
    It does NOT handle:
    - Strategy execution
    - Order management
    - Portfolio management
    - Risk management
    """
    
    def __init__(self, data_gateway: DataGateway):
        """
        Initialize data processor.
        
        Args:
            data_gateway: Data gateway for accessing market data
        """
        self.data_gateway = data_gateway
        self._initialized = False
        self._current_config: Optional[EngineConfig] = None
        
        logger.info("TradingDataProcessor initialized")
    
    def initialize(self, config: EngineConfig):
        """Initialize data processor with configuration."""
        self._current_config = config
        self._initialized = True
        
        logger.info(f"Data processor initialized for {len(config.symbols)} symbols")
        logger.info(f"Time range: {config.start_time} to {config.end_time}")
    
    def get_data_iterator(self, config: EngineConfig) -> Iterator[MarketDataPoint]:
        """
        Get data iterator for processing.
        
        Args:
            config: Engine configuration
            
        Yields:
            MarketDataPoint: Market data points in chronological order
        """
        if not self._initialized:
            raise RuntimeError("Data processor not initialized")
        
        logger.info("Starting data iteration...")
        
        try:
            # Get data subscription
            subscription = self.data_gateway.subscribe_to_data(
                symbols=config.symbols,
                start_time=config.start_time,
                end_time=config.end_time
            )
            
            # Iterate through data points
            for data_point in subscription:
                # Validate data point
                if self._validate_data_point(data_point):
                    yield data_point
                else:
                    logger.warning(f"Invalid data point skipped: {data_point}")
            
            logger.info("Data iteration completed")
            
        except Exception as e:
            logger.error(f"Data iteration failed: {str(e)}")
            raise
    
    def process_data_point(self, data_point: MarketDataPoint) -> Dict[str, Any]:
        """
        Process a single data point for strategy consumption.
        
        Args:
            data_point: Raw market data point
            
        Returns:
            Dict[str, Any]: Processed data for strategies
        """
        if not self._initialized:
            raise RuntimeError("Data processor not initialized")
        
        try:
            # Transform data point into strategy-friendly format
            processed_data = {
                'symbol': data_point.symbol,
                'timestamp': data_point.timestamp,
                'price': data_point.price,
                'volume': data_point.volume,
                'open': data_point.open,
                'high': data_point.high,
                'low': data_point.low,
                'close': data_point.close,
                'metadata': {
                    'source': data_point.source,
                    'quality': self._assess_data_quality(data_point)
                }
            }
            
            return processed_data
            
        except Exception as e:
            logger.error(f"Data point processing failed: {str(e)}")
            raise
    
    def _validate_data_point(self, data_point: MarketDataPoint) -> bool:
        """
        Validate a data point for correctness.
        
        Args:
            data_point: Market data point to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        try:
            # Check required fields
            if not data_point.symbol or not data_point.timestamp:
                return False
            
            # Check price validity
            if data_point.price <= 0:
                return False
            
            # Check OHLC consistency
            if not self._check_ohlc_consistency(data_point):
                return False
            
            # Check volume validity
            if data_point.volume < 0:
                return False
            
            return True
            
        except Exception:
            return False
    
    def _check_ohlc_consistency(self, data_point: MarketDataPoint) -> bool:
        """
        Check OHLC data consistency.
        
        Args:
            data_point: Market data point
            
        Returns:
            bool: True if OHLC data is consistent
        """
        try:
            # High should be >= all other prices
            if data_point.high < max(data_point.open, data_point.close, data_point.low):
                return False
            
            # Low should be <= all other prices
            if data_point.low > min(data_point.open, data_point.close, data_point.high):
                return False
            
            return True
            
        except Exception:
            return False
    
    def _assess_data_quality(self, data_point: MarketDataPoint) -> str:
        """
        Assess data quality.
        
        Args:
            data_point: Market data point
            
        Returns:
            str: Quality assessment (high, medium, low)
        """
        try:
            # Simple quality assessment based on volume and price movement
            volume_score = 1 if data_point.volume > 0 else 0
            price_movement_score = 1 if abs(data_point.close - data_point.open) > 0 else 0
            
            total_score = volume_score + price_movement_score
            
            if total_score >= 2:
                return "high"
            elif total_score >= 1:
                return "medium"
            else:
                return "low"
                
        except Exception:
            return "low"
    
    def finalize(self):
        """Finalize data processor."""
        if self._initialized:
            logger.info("Data processor finalized")
            self._initialized = False
            self._current_config = None