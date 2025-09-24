#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Notification Service Port

This module defines the abstract interface for notification services.
NO implementation details - only the contract for notification operations.

SEPARATION OF CONCERNS:
- Application layer defines WHAT notifications are needed
- Adapter layer implements HOW notifications are sent (email, SMS, Slack, etc.)
- Domain layer remains pure with no notification service knowledge
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from enum import Enum

from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.money import Money


class NotificationPriority(str, Enum):
    """Notification priority levels."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class NotificationType(str, Enum):
    """Types of notifications."""
    TRADE_EXECUTED = "TRADE_EXECUTED"
    ORDER_FILLED = "ORDER_FILLED"
    ORDER_CANCELLED = "ORDER_CANCELLED"
    RISK_LIMIT_BREACHED = "RISK_LIMIT_BREACHED"
    SYSTEM_ERROR = "SYSTEM_ERROR"
    MARKET_ALERT = "MARKET_ALERT"
    PORTFOLIO_UPDATE = "PORTFOLIO_UPDATE"


class NotificationService(ABC):
    """
    Abstract service interface for notification operations.
    
    This port defines the contract for sending notifications without
    specifying implementation details (email servers, API keys, etc.).
    """
    
    @abstractmethod
    def send_notification(self, notification: 'Notification') -> 'NotificationResult':
        """
        Send a notification.
        
        Args:
            notification: Notification to send
            
        Returns:
            NotificationResult with send status
        """
        pass
    
    @abstractmethod
    def send_bulk_notifications(self, notifications: List['Notification']) -> List['NotificationResult']:
        """
        Send multiple notifications.
        
        Args:
            notifications: List of notifications to send
            
        Returns:
            List of NotificationResult for each notification
        """
        pass
    
    @abstractmethod
    def is_service_available(self) -> bool:
        """
        Check if notification service is available.
        
        Returns:
            True if service is available, False otherwise
        """
        pass
    
    @abstractmethod
    def get_delivery_status(self, notification_id: str) -> 'DeliveryStatus':
        """
        Get delivery status of a notification.
        
        Args:
            notification_id: ID of notification to check
            
        Returns:
            DeliveryStatus with current status
        """
        pass


class Notification:
    """Notification message."""
    
    def __init__(self, 
                 notification_type: NotificationType,
                 title: str,
                 message: str,
                 priority: NotificationPriority = NotificationPriority.MEDIUM,
                 recipients: Optional[List[str]] = None,
                 metadata: Optional[Dict[str, Any]] = None):
        self.notification_type = notification_type
        self.title = title
        self.message = message
        self.priority = priority
        self.recipients = recipients or []
        self.metadata = metadata or {}
    
    @classmethod
    def trade_executed(cls, symbol: Symbol, quantity: int, price: Money) -> 'Notification':
        """Create trade executed notification."""
        return cls(
            notification_type=NotificationType.TRADE_EXECUTED,
            title="Trade Executed",
            message=f"Executed trade: {quantity} shares of {symbol.value} at {price}",
            priority=NotificationPriority.MEDIUM,
            metadata={
                'symbol': symbol.value,
                'quantity': quantity,
                'price': float(price.value)
            }
        )
    
    @classmethod
    def risk_limit_breached(cls, limit_type: str, current_value: float, limit_value: float) -> 'Notification':
        """Create risk limit breached notification."""
        return cls(
            notification_type=NotificationType.RISK_LIMIT_BREACHED,
            title="Risk Limit Breached",
            message=f"Risk limit breached: {limit_type} = {current_value}, limit = {limit_value}",
            priority=NotificationPriority.CRITICAL,
            metadata={
                'limit_type': limit_type,
                'current_value': current_value,
                'limit_value': limit_value
            }
        )
    
    @classmethod
    def system_error(cls, error_message: str, component: str) -> 'Notification':
        """Create system error notification."""
        return cls(
            notification_type=NotificationType.SYSTEM_ERROR,
            title="System Error",
            message=f"System error in {component}: {error_message}",
            priority=NotificationPriority.HIGH,
            metadata={
                'component': component,
                'error_message': error_message
            }
        )


class NotificationResult:
    """Result of notification send operation."""
    
    def __init__(self, success: bool, notification_id: Optional[str] = None,
                 error_message: Optional[str] = None):
        self.success = success
        self.notification_id = notification_id
        self.error_message = error_message
    
    @classmethod
    def success_result(cls, notification_id: str) -> 'NotificationResult':
        """Create successful notification result."""
        return cls(success=True, notification_id=notification_id)
    
    @classmethod
    def failure_result(cls, error_message: str) -> 'NotificationResult':
        """Create failed notification result."""
        return cls(success=False, error_message=error_message)


class DeliveryStatus:
    """Notification delivery status."""
    
    def __init__(self, status: str, delivered_at: Optional[str] = None,
                 error_message: Optional[str] = None):
        self.status = status
        self.delivered_at = delivered_at
        self.error_message = error_message
    
    def is_delivered(self) -> bool:
        """Check if notification was delivered."""
        return self.status.upper() == 'DELIVERED'
    
    def is_failed(self) -> bool:
        """Check if notification delivery failed."""
        return self.status.upper() == 'FAILED'
    
    def is_pending(self) -> bool:
        """Check if notification is still pending."""
        return self.status.upper() in ['PENDING', 'SENDING']