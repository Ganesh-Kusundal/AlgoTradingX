#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Email Notification Service Adapter

This module implements notification operations using email.
Contains ALL email service integration logic.

SEPARATION OF CONCERNS:
- This adapter handles ALL email service concerns (SMTP, formatting, etc.)
- Business logic has NO knowledge of email implementation
- Email servers, authentication, templates handled here
"""

import logging
import smtplib
import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from src.application.ports.notification_service import (
    NotificationService, Notification, NotificationResult, DeliveryStatus,
    NotificationPriority, NotificationType
)

logger = logging.getLogger(__name__)


class EmailNotificationService(NotificationService):
    """
    Email notification service adapter.
    
    Contains ALL email service concerns:
    - SMTP connection management
    - Email formatting and templates
    - Authentication handling
    - Delivery tracking
    - Error handling for email failures
    """
    
    def __init__(self, 
                 smtp_server: str = "localhost",
                 smtp_port: int = 587,
                 username: Optional[str] = None,
                 password: Optional[str] = None,
                 from_email: str = "trading-system@example.com",
                 use_tls: bool = True):
        """
        Initialize email notification service.
        
        Args:
            smtp_server: SMTP server hostname
            smtp_port: SMTP server port
            username: SMTP username (optional)
            password: SMTP password (optional)
            from_email: From email address
            use_tls: Whether to use TLS encryption
        """
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
        self.from_email = from_email
        self.use_tls = use_tls
        
        # External service state - all email service concerns
        self._sent_notifications: Dict[str, Dict] = {}
        self._service_available = True
        
        logger.info(f"Email notification service initialized: {smtp_server}:{smtp_port}")
    
    def send_notification(self, notification: Notification) -> NotificationResult:
        """
        Send email notification - handles all email service concerns.
        
        Args:
            notification: Notification to send
            
        Returns:
            NotificationResult with send status
        """
        try:
            # Generate notification ID - external service concern
            notification_id = str(uuid.uuid4())
            
            # Check service availability - external service concern
            if not self._service_available:
                return NotificationResult.failure_result("Email service unavailable")
            
            # Format email message - external service formatting
            email_message = self._create_email_message(notification)
            
            # Send email via SMTP - external service integration
            success = self._send_email(email_message, notification.recipients)
            
            if success:
                # Track sent notification - external service state management
                self._sent_notifications[notification_id] = {
                    'notification': notification,
                    'sent_at': datetime.now(),
                    'status': 'DELIVERED',
                    'recipients': notification.recipients
                }
                
                logger.info(f"Email notification sent: {notification_id}")
                return NotificationResult.success_result(notification_id)
            else:
                return NotificationResult.failure_result("Failed to send email")
                
        except Exception as e:
            logger.error(f"Failed to send email notification: {e}")
            return NotificationResult.failure_result(str(e))
    
    def send_bulk_notifications(self, notifications: List[Notification]) -> List[NotificationResult]:
        """Send multiple email notifications - external service batch processing."""
        results = []
        
        for notification in notifications:
            result = self.send_notification(notification)
            results.append(result)
        
        logger.info(f"Sent {len(notifications)} bulk email notifications")
        return results
    
    def is_service_available(self) -> bool:
        """Check if email service is available - external service health check."""
        try:
            # Test SMTP connection - external service connectivity check
            with smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=10) as server:
                if self.use_tls:
                    server.starttls()
                
                if self.username and self.password:
                    server.login(self.username, self.password)
                
                self._service_available = True
                return True
                
        except Exception as e:
            logger.warning(f"Email service unavailable: {e}")
            self._service_available = False
            return False
    
    def get_delivery_status(self, notification_id: str) -> DeliveryStatus:
        """Get delivery status - external service query."""
        if notification_id in self._sent_notifications:
            notification_data = self._sent_notifications[notification_id]
            return DeliveryStatus(
                status=notification_data['status'],
                delivered_at=notification_data['sent_at'].isoformat(),
                error_message=None
            )
        
        return DeliveryStatus(
            status="NOT_FOUND",
            error_message="Notification not found"
        )
    
    def _create_email_message(self, notification: Notification) -> MIMEMultipart:
        """
        Create email message from notification - external service formatting.
        
        Args:
            notification: Notification to format
            
        Returns:
            Formatted email message
        """
        # Create email message - external service formatting concern
        message = MIMEMultipart()
        message['From'] = self.from_email
        message['To'] = ', '.join(notification.recipients) if notification.recipients else self.from_email
        message['Subject'] = self._format_subject(notification)
        
        # Create email body - external service template concern
        body = self._format_email_body(notification)
        message.attach(MIMEText(body, 'html'))
        
        return message
    
    def _format_subject(self, notification: Notification) -> str:
        """Format email subject - external service formatting."""
        priority_prefix = ""
        if notification.priority == NotificationPriority.CRITICAL:
            priority_prefix = "[CRITICAL] "
        elif notification.priority == NotificationPriority.HIGH:
            priority_prefix = "[HIGH] "
        
        return f"{priority_prefix}Trading System: {notification.title}"
    
    def _format_email_body(self, notification: Notification) -> str:
        """Format email body with HTML template - external service formatting."""
        # HTML email template - external service presentation concern
        html_template = """
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #f0f0f0; padding: 10px; border-radius: 5px; }}
                .content {{ margin: 20px 0; }}
                .metadata {{ background-color: #f9f9f9; padding: 10px; border-radius: 5px; margin-top: 20px; }}
                .priority-critical {{ color: #d32f2f; font-weight: bold; }}
                .priority-high {{ color: #f57c00; font-weight: bold; }}
                .priority-medium {{ color: #388e3c; }}
                .priority-low {{ color: #757575; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h2>{title}</h2>
                <p class="priority-{priority_class}">Priority: {priority}</p>
            </div>
            
            <div class="content">
                <p>{message}</p>
            </div>
            
            <div class="metadata">
                <h3>Notification Details</h3>
                <p><strong>Type:</strong> {notification_type}</p>
                <p><strong>Timestamp:</strong> {timestamp}</p>
                {metadata_html}
            </div>
            
            <hr>
            <p><em>This is an automated message from the Trading System.</em></p>
        </body>
        </html>
        """
        
        # Format metadata - external service data formatting
        metadata_html = ""
        if notification.metadata:
            metadata_html = "<h4>Additional Information:</h4><ul>"
            for key, value in notification.metadata.items():
                metadata_html += f"<li><strong>{key}:</strong> {value}</li>"
            metadata_html += "</ul>"
        
        # Fill template - external service template processing
        return html_template.format(
            title=notification.title,
            priority=notification.priority.value,
            priority_class=notification.priority.value.lower(),
            message=notification.message.replace('\n', '<br>'),
            notification_type=notification.notification_type.value,
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            metadata_html=metadata_html
        )
    
    def _send_email(self, message: MIMEMultipart, recipients: List[str]) -> bool:
        """
        Send email via SMTP - external service integration.
        
        Args:
            message: Email message to send
            recipients: List of recipient email addresses
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            # Connect to SMTP server - external service connection
            with smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=30) as server:
                if self.use_tls:
                    server.starttls()
                
                # Authenticate if credentials provided - external service auth
                if self.username and self.password:
                    server.login(self.username, self.password)
                
                # Send email - external service operation
                text = message.as_string()
                recipient_list = recipients if recipients else [self.from_email]
                
                server.sendmail(self.from_email, recipient_list, text)
                
                logger.debug(f"Email sent to {len(recipient_list)} recipients")
                return True
                
        except smtplib.SMTPException as e:
            logger.error(f"SMTP error sending email: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error sending email: {e}")
            return False
    
    def set_service_availability(self, available: bool) -> None:
        """Set service availability - external service simulation control."""
        self._service_available = available
        logger.info(f"Email service availability set to: {available}")
    
    def get_sent_notifications_count(self) -> int:
        """Get count of sent notifications - external service reporting."""
        return len(self._sent_notifications)
    
    def clear_notification_history(self) -> None:
        """Clear notification history - external service utility."""
        self._sent_notifications.clear()
        logger.info("Email notification history cleared")
    
    def get_service_stats(self) -> Dict[str, Any]:
        """Get email service statistics - external service reporting."""
        return {
            'smtp_server': self.smtp_server,
            'smtp_port': self.smtp_port,
            'from_email': self.from_email,
            'use_tls': self.use_tls,
            'service_available': self._service_available,
            'total_sent': len(self._sent_notifications),
            'sent_by_type': self._get_notifications_by_type(),
            'sent_by_priority': self._get_notifications_by_priority()
        }
    
    def _get_notifications_by_type(self) -> Dict[str, int]:
        """Get notification count by type - external service analytics."""
        type_counts = {}
        for notification_data in self._sent_notifications.values():
            notification_type = notification_data['notification'].notification_type.value
            type_counts[notification_type] = type_counts.get(notification_type, 0) + 1
        return type_counts
    
    def _get_notifications_by_priority(self) -> Dict[str, int]:
        """Get notification count by priority - external service analytics."""
        priority_counts = {}
        for notification_data in self._sent_notifications.values():
            priority = notification_data['notification'].priority.value
            priority_counts[priority] = priority_counts.get(priority, 0) + 1
        return priority_counts