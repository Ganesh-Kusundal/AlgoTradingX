#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Event Bus Port interface."""

from abc import ABC, abstractmethod
from typing import Any


class EventBusPort(ABC):
    """Port for event publishing and subscription."""

    @abstractmethod
    def publish(self, event: Any) -> None:
        """
        Publish an event to all subscribers.

        Args:
            event: Event to publish
        """
        pass

    @abstractmethod
    def subscribe(self, event_type: type, handler: callable) -> None:
        """
        Subscribe to events of a specific type.

        Args:
            event_type: Type of event to subscribe to
            handler: Function to call when event is published
        """
        pass

    @abstractmethod
    def unsubscribe(self, event_type: type, handler: callable) -> None:
        """
        Unsubscribe from events of a specific type.

        Args:
            event_type: Type of event to unsubscribe from
            handler: Handler function to remove
        """
        pass
