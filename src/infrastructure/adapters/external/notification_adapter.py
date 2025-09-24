#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Notification Adapter

Alerts/notifications
"""

class NotificationAdapter:
    def __init__(self, notification_service=None):
        self.notification_service = notification_service
        
    def send_email(self, recipient, subject, message):
        """
        Send email notification
        """
        if self.notification_service:
            self.notification_service.send_email(recipient, subject, message)
        else:
            # Simulate email sending
            print(f"EMAIL: To: {recipient}, Subject: {subject}, Message: {message}")
            
    def send_sms(self, recipient, message):
        """
        Send SMS notification
        """
        if self.notification_service:
            self.notification_service.send_sms(recipient, message)
        else:
            # Simulate SMS sending
            print(f"SMS: To: {recipient}, Message: {message}")
            
    def send_alert(self, alert_type, message, severity="INFO"):
        """
        Send alert notification
        """
        # Implementation here
        print(f"ALERT [{severity}]: {alert_type} - {message}")