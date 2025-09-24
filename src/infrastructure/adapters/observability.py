#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Structured logging and monitoring system.
"""

import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime
from pathlib import Path
import traceback

# Set up structured logging
class StructuredLogger:
    """Structured logger for consistent logging across the system."""
    
    def __init__(self, name: str, log_file: str = None):
        """
        Initialize structured logger.
        
        Args:
            name: Logger name
            log_file: Optional file to log to
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Add console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # Add file handler if specified
        if log_file:
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
            
    def info(self, message: str, **kwargs):
        """Log info message with structured data."""
        if kwargs:
            message = f"{message} | {json.dumps(kwargs, default=str)}"
        self.logger.info(message)
        
    def warning(self, message: str, **kwargs):
        """Log warning message with structured data."""
        if kwargs:
            message = f"{message} | {json.dumps(kwargs, default=str)}"
        self.logger.warning(message)
        
    def error(self, message: str, exception: Exception = None, **kwargs):
        """Log error message with structured data."""
        if exception:
            kwargs['exception'] = str(exception)
            kwargs['traceback'] = traceback.format_exc()
        if kwargs:
            message = f"{message} | {json.dumps(kwargs, default=str)}"
        self.logger.error(message)
        
    def debug(self, message: str, **kwargs):
        """Log debug message with structured data."""
        if kwargs:
            message = f"{message} | {json.dumps(kwargs, default=str)}"
        self.logger.debug(message)


class MetricsCollector:
    """Metrics collector for system monitoring."""
    
    def __init__(self, metrics_file: str = "data/metrics/metrics.jsonl"):
        """
        Initialize metrics collector.
        
        Args:
            metrics_file: File to store metrics in JSONL format
        """
        self.metrics_file = Path(metrics_file)
        self.metrics_file.parent.mkdir(parents=True, exist_ok=True)
        
    def record_metric(self, metric_name: str, value: float, tags: Dict[str, str] = None):
        """
        Record a metric.
        
        Args:
            metric_name: Name of the metric
            value: Metric value
            tags: Optional tags for the metric
        """
        metric_record = {
            "timestamp": datetime.now().isoformat(),
            "metric_name": metric_name,
            "value": value,
            "tags": tags or {}
        }
        
        # Append to JSONL file
        with open(self.metrics_file, 'a') as f:
            f.write(json.dumps(metric_record, default=str) + '\n')
            
    def record_latency(self, operation: str, latency: float, **tags):
        """
        Record operation latency.
        
        Args:
            operation: Name of the operation
            latency: Latency in seconds
            tags: Additional tags
        """
        self.record_metric("latency", latency, {
            "operation": operation,
            **tags
        })
        
    def record_counter(self, counter_name: str, increment: int = 1, **tags):
        """
        Record a counter metric.
        
        Args:
            counter_name: Name of the counter
            increment: Increment value (default: 1)
            tags: Additional tags
        """
        self.record_metric(f"counter.{counter_name}", increment, tags)
        
    def record_gauge(self, gauge_name: str, value: float, **tags):
        """
        Record a gauge metric.
        
        Args:
            gauge_name: Name of the gauge
            value: Gauge value
            tags: Additional tags
        """
        self.record_metric(f"gauge.{gauge_name}", value, tags)


class ExecutionLogger:
    """Execution logger for audit trail."""
    
    def __init__(self, log_file: str = "data/logs/execution.jsonl"):
        """
        Initialize execution logger.
        
        Args:
            log_file: File to store execution logs in JSONL format
        """
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        
    def log_event(self, event_type: str, event_data: Dict[str, Any]):
        """
        Log an execution event.
        
        Args:
            event_type: Type of event
            event_data: Event data
        """
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "event_data": event_data
        }
        
        # Append to JSONL file
        with open(self.log_file, 'a') as f:
            f.write(json.dumps(log_entry, default=str) + '\n')
            
    def log_order_submission(self, order_id: str, symbol: str, quantity: float, price: float):
        """Log order submission event."""
        self.log_event("order_submitted", {
            "order_id": order_id,
            "symbol": symbol,
            "quantity": quantity,
            "price": price
        })
        
    def log_order_fill(self, order_id: str, fill_price: float, fill_quantity: float, commission: float):
        """Log order fill event."""
        self.log_event("order_filled", {
            "order_id": order_id,
            "fill_price": fill_price,
            "fill_quantity": fill_quantity,
            "commission": commission
        })
        
    def log_strategy_signal(self, strategy_name: str, symbol: str, signal_type: str, strength: float):
        """Log strategy signal event."""
        self.log_event("strategy_signal", {
            "strategy_name": strategy_name,
            "symbol": symbol,
            "signal_type": signal_type,
            "strength": strength
        })


# DEPRECATED: Global instances replaced with RegistryManager
# Use src.infrastructure.adapters.registry_manager.RegistryManager instead

import warnings
from src.infrastructure.adapters.registry_manager import create_registry_manager

# Create default registry for backward compatibility
_default_registry = create_registry_manager()

# Initialize default instances
_default_registry.register_metrics_collector("default", MetricsCollector())
_default_registry.register_execution_logger("default", ExecutionLogger())


def get_logger(name: str) -> StructuredLogger:
    """Get a structured logger instance."""
    return StructuredLogger(name)


def get_metrics_collector() -> MetricsCollector:
    """DEPRECATED: Use RegistryManager instead."""
    warnings.warn(
        "Global metrics collector is deprecated. Use RegistryManager with dependency injection.",
        DeprecationWarning,
        stacklevel=2
    )
    return _default_registry.get_metrics_collector()


def get_execution_logger() -> ExecutionLogger:
    """DEPRECATED: Use RegistryManager instead."""
    warnings.warn(
        "Global execution logger is deprecated. Use RegistryManager with dependency injection.",
        DeprecationWarning,
        stacklevel=2
    )
    return _default_registry.get_execution_logger()