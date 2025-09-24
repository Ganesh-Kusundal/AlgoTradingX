#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Centralized error handling for the trading system."""

import logging
import traceback
from typing import Optional, Dict, Any, Callable
from functools import wraps
from datetime import datetime
from .exceptions import TradingSystemError
from .domain_events import event_publisher, DomainEvent

logger = logging.getLogger(__name__)

class ErrorEvent(DomainEvent):
    """Event representing system errors."""
    def __init__(self, error: Exception, context: Dict[str, Any]):
        super().__init__()
        self.error = error
        self.context = context
        self.traceback = traceback.format_exc()

class ErrorHandler:
    """
    Centralized error handler for the trading system.
    Handles logging, notification, and error recovery.
    """
    def __init__(self):
        self._error_handlers: Dict[type, Callable] = {}
        self._recovery_handlers: Dict[str, Callable] = {}
        self._error_counts: Dict[str, int] = {}
        
    def register_handler(self, error_type: type, handler: Callable) -> None:
        """
        Register a handler for a specific error type.
        
        Args:
            error_type: Type of error to handle
            handler: Callable to handle the error
        """
        self._error_handlers[error_type] = handler
        
    def register_recovery(self, error_code: str, recovery: Callable) -> None:
        """
        Register a recovery function for an error code.
        
        Args:
            error_code: Error code to handle
            recovery: Recovery function to call
        """
        self._recovery_handlers[error_code] = recovery

    def handle_error(self, error: Exception, context: Dict[str, Any]) -> None:
        """
        Handle an error with context.
        
        Args:
            error: Exception that occurred
            context: Dictionary with error context
        """
        # Track error counts
        error_type = type(error).__name__
        self._error_counts[error_type] = self._error_counts.get(error_type, 0) + 1
        
        # Create and publish error event
        event = ErrorEvent(error, context)
        event_publisher.publish(event)
        
        # Log error with context
        logger.error(
            f"Error: {str(error)}\n"
            f"Type: {error_type}\n"
            f"Context: {context}\n"
            f"Stack Trace:\n{event.traceback}"
        )
        
        # Call specific handler if registered
        for error_class, handler in self._error_handlers.items():
            if isinstance(error, error_class):
                try:
                    handler(error, context)
                except Exception as e:
                    logger.error(f"Error handler failed: {str(e)}")
        
        # Attempt recovery if available
        if isinstance(error, TradingSystemError):
            if error.error_code in self._recovery_handlers:
                try:
                    self._recovery_handlers[error.error_code](error, context)
                except Exception as e:
                    logger.error(f"Recovery handler failed: {str(e)}")

    def get_error_stats(self) -> Dict[str, Any]:
        """Get error statistics."""
        return {
            'counts': self._error_counts.copy(),
            'total': sum(self._error_counts.values())
        }

# DEPRECATED: Global error handler replaced with RegistryManager
# Use src.infrastructure.adapters.registry_manager.RegistryManager instead

import warnings

# Create default instance for backward compatibility
error_handler = ErrorHandler()

def get_error_handler() -> ErrorHandler:
    """DEPRECATED: Use RegistryManager instead."""
    warnings.warn(
        "Global error handler is deprecated. Use RegistryManager with dependency injection.",
        DeprecationWarning,
        stacklevel=2
    )
    return error_handler

def handle_errors(context_provider: Optional[Callable] = None):
    """
    Decorator for automatic error handling.
    
    Args:
        context_provider: Optional callable that returns additional context
        
    Example:
        @handle_errors(lambda: {'strategy': 'MA_Crossover'})
        def run_strategy():
            ...
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                context = {
                    'function': func.__name__,
                    'args': str(args),
                    'kwargs': str(kwargs),
                    'timestamp': datetime.now().isoformat()
                }
                
                # Add additional context if provider specified
                if context_provider:
                    try:
                        context.update(context_provider())
                    except Exception as ce:
                        logger.warning(f"Context provider failed: {str(ce)}")
                
                error_handler.handle_error(e, context)
                raise  # Re-raise after handling
                
        return wrapper
    return decorator

# Example usage:
@error_handler.register_handler(ValueError)
def handle_validation_error(error: ValueError, context: Dict[str, Any]) -> None:
    """Handle validation errors."""
    logger.warning(f"Validation error in {context.get('function')}: {str(error)}")

@error_handler.register_recovery('MARKET_DATA_ERROR')
def recover_market_data(error: TradingSystemError, context: Dict[str, Any]) -> None:
    """Attempt to recover from market data errors."""
    logger.info(f"Attempting market data recovery for {error.details.get('symbol')}")
    # Implementation would go here