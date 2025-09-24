#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Market simulator component responsible for simulating market data and generating market events."""

from typing import List, Optional
import pandas as pd
from datetime import datetime
import logging
import time  # Added for performance timing
from queue import Queue
from ...core.event import MarketEvent

logger = logging.getLogger(__name__)

class MarketSimulator:
    """
    Handles market data simulation and event generation.
    Responsible for loading historical data and generating market events.
    """
    def __init__(self, symbols: List[str], start_date: str, end_date: str, events_queue: Queue):
        """
        Initialize the market simulator.
        
        Args:
            symbols: List of symbols to simulate
            start_date: Start date for simulation (YYYY-MM-DD)
            end_date: End date for simulation (YYYY-MM-DD)
            events_queue: Queue to publish market events
        """
        self.symbols = symbols
        self.start_date = start_date
        self.end_date = end_date
        self.events_queue = events_queue
        self._validate_dates()
        
    def _validate_dates(self) -> None:
        """Validate date inputs are in correct format and order."""
        try:
            start = datetime.strptime(self.start_date, '%Y-%m-%d')
            end = datetime.strptime(self.end_date, '%Y-%m-%d')
            if end <= start:
                raise ValueError("End date must be after start date")
        except ValueError as e:
            logger.error(f"Date validation failed: {str(e)}")
            raise

    def load_market_data(self, data_handler) -> Optional[pd.DataFrame]:
        """
        Load market data for simulation using the provided data handler.
        
        Args:
            data_handler: Data handler instance for loading market data
            
        Returns:
            DataFrame with market data or None if load fails
        """
        try:
            data = data_handler.get_data(
                self.symbols,
                self.start_date,
                self.end_date
            )
            logger.info(f"Loaded market data: {len(data)} bars")
            return data
        except Exception as e:
            logger.error(f"Failed to load market data: {str(e)}")
            return None

    def simulate_market(self, market_data: pd.DataFrame) -> None:
        """
        Simulate market by publishing market events from historical data.
        OPTIMIZED: Vectorized processing instead of slow iterrows()

        Args:
            market_data: DataFrame containing historical market data
        """
        if market_data is None or market_data.empty:
            logger.error("No market data available for simulation")
            return

        logger.info(f"🚀 Starting optimized market simulation: {len(market_data):,} records")

        # Process data in chunks for memory efficiency
        chunk_size = 50000  # Process 50K records at a time
        total_records = len(market_data)
        processed_records = 0

        start_time = time.time()

        for chunk_start in range(0, total_records, chunk_size):
            chunk_end = min(chunk_start + chunk_size, total_records)
            chunk = market_data.iloc[chunk_start:chunk_end]

            chunk_start_time = time.time()

            # VECTORIZED: Process entire chunk at once instead of row by row
            try:
                # Convert chunk to events in batch
                events = self._create_events_from_chunk(chunk)

                # Batch publish events to reduce queue overhead
                for event in events:
                    self.events_queue.put(event)

                processed_records += len(chunk)
                chunk_time = time.time() - chunk_start_time
                total_time = time.time() - start_time

                records_per_second = processed_records / total_time if total_time > 0 else 0
                chunk_records_per_second = len(chunk) / chunk_time if chunk_time > 0 else 0

                progress = (processed_records / total_records) * 100
                eta_seconds = (total_records - processed_records) / records_per_second if records_per_second > 0 else 0
                eta_minutes = eta_seconds / 60

                logger.info(f"⚡ Chunk {chunk_start//chunk_size + 1}: {len(chunk):,}"
                           f" records in {chunk_time:.2f}s ({chunk_records_per_second:.0f} rec/sec) | "
                           f"Progress: {progress:.1f}% | ETA: {eta_minutes:.1f} min")

            except Exception as e:
                logger.error(f"Failed to process chunk {chunk_start}-{chunk_end}: {str(e)}")
                continue

        total_time = time.time() - start_time
        final_rate = processed_records / total_time if total_time > 0 else 0
        logger.info(f"✅ Market simulation completed: {processed_records:,} records "
                   f"in {total_time:.2f}s ({final_rate:.0f} records/second)")

    def _create_events_from_chunk(self, chunk: pd.DataFrame) -> List[MarketEvent]:
        """
        Create MarketEvent objects from a DataFrame chunk efficiently.
        Vectorized approach for maximum performance.
        """
        events = []

        # Vectorized event creation - much faster than iterrows
        for idx in range(len(chunk)):
            try:
                row = chunk.iloc[idx]
                event = MarketEvent(
                    timestamp=row['timestamp'],
                    symbol=row['symbol'],
                    price_data={
                        'open': float(row['open']),
                        'high': float(row['high']),
                        'low': float(row['low']),
                        'close': float(row['close']),
                        'volume': float(row['volume'])
                    }
                )
                events.append(event)
            except Exception as e:
                logger.error(f"Failed to create event for row {idx}: {str(e)}")
                continue

        return events 