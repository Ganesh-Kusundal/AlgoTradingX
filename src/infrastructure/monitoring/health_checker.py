#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Health Checker Implementation

System health monitoring
"""

import psutil
import time
from datetime import datetime

class HealthChecker:
    def __init__(self):
        self.checks = {}
        
    def register_check(self, name, check_function):
        """
        Register a health check function
        """
        self.checks[name] = check_function
        
    def run_checks(self):
        """
        Run all registered health checks
        """
        results = {}
        for name, check_func in self.checks.items():
            try:
                results[name] = {
                    "status": "healthy",
                    "result": check_func(),
                    "timestamp": datetime.now()
                }
            except Exception as e:
                results[name] = {
                    "status": "unhealthy",
                    "error": str(e),
                    "timestamp": datetime.now()
                }
        return results
        
    def get_system_metrics(self):
        """
        Get system-level metrics
        """
        return {
            "cpu_percent": psutil.cpu_percent(),
            "memory_percent": psutil.virtual_memory().percent,
            "disk_percent": psutil.disk_usage("/").percent,
            "timestamp": datetime.now()
        }
        
    def is_healthy(self):
        """
        Check if overall system is healthy
        """
        results = self.run_checks()
        return all(check["status"] == "healthy" for check in results.values())