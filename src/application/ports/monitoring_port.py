#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Monitoring Port interface."""

from abc import ABC, abstractmethod
from typing import Dict, Any


class MonitoringPort(ABC):
    """Port for monitoring and observability."""

    @abstractmethod
    def record_metric(self, name: str, value: float, tags: Dict[str, str] = None) -> None:
        """
        Record a metric value.

        Args:
            name: Metric name
            value: Metric value
            tags: Optional tags for the metric
        """
        pass

    @abstractmethod
    def record_event(self, event_name: str, data: Dict[str, Any]) -> None:
        """
        Record a business event.

        Args:
            event_name: Name of the event
            data: Event data
        """
        pass

    @abstractmethod
    def log_message(self, level: str, message: str, data: Dict[str, Any] = None) -> None:
        """
        Log a structured message.

        Args:
            level: Log level (DEBUG, INFO, WARN, ERROR)
            message: Log message
            data: Structured data for the log entry
        """
        pass
