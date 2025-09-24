#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Alert Manager Implementation

Threshold-based alerting
"""

import smtplib
from email.mime.text import MIMEText
from datetime import datetime, timedelta

class AlertManager:
    def __init__(self, notification_adapter=None):
        self.notification_adapter = notification_adapter
        self.alert_rules = []
        self.alert_history = []
        
    def add_alert_rule(self, name, metric, threshold, comparison=">", severity="WARNING"):
        """
        Add an alert rule
        """
        self.alert_rules.append({
            "name": name,
            "metric": metric,
            "threshold": threshold,
            "comparison": comparison,
            "severity": severity
        })
        
    def check_alerts(self, metrics):
        """
        Check metrics against alert rules
        """
        triggered_alerts = []
        
        for rule in self.alert_rules:
            metric_value = metrics.get(rule["metric"])
            if metric_value is None:
                continue
                
            # Check threshold
            triggered = False
            if rule["comparison"] == ">":
                triggered = metric_value > rule["threshold"]
            elif rule["comparison"] == "<":
                triggered = metric_value < rule["threshold"]
            elif rule["comparison"] == ">=":
                triggered = metric_value >= rule["threshold"]
            elif rule["comparison"] == "<=":
                triggered = metric_value <= rule["threshold"]
            elif rule["comparison"] == "==":
                triggered = metric_value == rule["threshold"]
                
            if triggered:
                alert = {
                    "rule_name": rule["name"],
                    "metric": rule["metric"],
                    "value": metric_value,
                    "threshold": rule["threshold"],
                    "severity": rule["severity"],
                    "timestamp": datetime.now()
                }
                triggered_alerts.append(alert)
                self.send_alert(alert)
                
        return triggered_alerts
        
    def send_alert(self, alert):
        """
        Send alert notification
        """
        message = f"ALERT: {alert['rule_name']}
Metric: {alert['metric']}
Value: {alert['value']}
Threshold: {alert['threshold']}
Severity: {alert['severity']}"
        
        if self.notification_adapter:
            self.notification_adapter.send_alert(
                alert["rule_name"], 
                message, 
                alert["severity"]
            )
        else:
            print(f"[{alert['severity']}] {message}")
            
        # Add to history
        self.alert_history.append(alert)
        
    def get_recent_alerts(self, hours=24):
        """
        Get alerts from the last N hours
        """
        cutoff_time = datetime.now() - timedelta(hours=hours)
        return [alert for alert in self.alert_history if alert["timestamp"] > cutoff_time]
