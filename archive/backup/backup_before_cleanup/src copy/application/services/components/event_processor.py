#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Event processor component responsible for handling the event queue and coordinating between components."""

from typing import Optional
from queue import Queue
import logging
from dataclasses import dataclass
from ...core.event import MarketEvent, SignalEvent, OrderEvent, FillEvent

logger = logging.getLogger(__name__)

@dataclass
class EventProcessorConfig:
    """Configuration for event processor behavior."""
    max_events_per_iteration: int = 100
    continue_on_error: bool = False

class EventProcessor:
    """
    Handles the processing of events in the backtesting system.
    Coordinates between strategy, portfolio, and execution components.
    """
    def __init__(self, 
                 events_queue: Queue,
                 strategy: 'Strategy',
                 portfolio: 'Portfolio',
                 execution_handler: 'ExecutionHandler',
                 config: Optional[EventProcessorConfig] = None):
        """
        Initialize the event processor.
        
        Args:
            events_queue: Queue containing all system events
            strategy: Strategy instance for generating signals
            portfolio: Portfolio instance for position management
            execution_handler: Execution handler for order processing
            config: Optional configuration for processor behavior
        """
        self.events_queue = events_queue
        self.strategy = strategy
        self.portfolio = portfolio
        self.execution_handler = execution_handler
        self.config = config or EventProcessorConfig()
        
    def process_event(self, event) -> None:
        """
        Process a single event based on its type.
        
        Args:
            event: Event object to process
        """
        try:
            if isinstance(event, MarketEvent):
                self._handle_market_event(event)
            elif isinstance(event, SignalEvent):
                self._handle_signal_event(event)
            elif isinstance(event, OrderEvent):
                self._handle_order_event(event)
            elif isinstance(event, FillEvent):
                self._handle_fill_event(event)
            else:
                logger.warning(f"Unknown event type: {type(event)}")
        except Exception as e:
            logger.error(f"Error processing event: {str(e)}")
            if not self.config.continue_on_error:
                raise

    def _handle_market_event(self, event: MarketEvent) -> None:
        """Handle market data update event."""
        self.strategy.calculate_signals(event)
        self.portfolio.update_timeindex(event)

    def _handle_signal_event(self, event: SignalEvent) -> None:
        """Handle strategy signal event."""
        self.portfolio.update_signal(event)

    def _handle_order_event(self, event: OrderEvent) -> None:
        """Handle order creation event."""
        self.execution_handler.execute_order(event)

    def _handle_fill_event(self, event: FillEvent) -> None:
        """Handle order fill event."""
        self.portfolio.update_fill(event)

    def process_events(self) -> bool:
        """
        Process all available events in the queue.
        
        Returns:
            bool: True if events were processed, False if queue was empty
        """
        if self.events_queue.empty():
            return False

        events_processed = 0
        while not self.events_queue.empty() and events_processed < self.config.max_events_per_iteration:
            try:
                event = self.events_queue.get()
                self.process_event(event)
                events_processed += 1
            except Exception as e:
                logger.error(f"Failed processing event batch: {str(e)}")
                if not self.config.continue_on_error:
                    raise
        
        logger.debug(f"Processed {events_processed} events")
        return True