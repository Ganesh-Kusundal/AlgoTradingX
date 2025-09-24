#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Latency Tracker Implementation

End-to-end latency tracking
"""

import time
from collections import defaultdict

class LatencyTracker:
    def __init__(self):
        self.latencies = defaultdict(list)
        
    def start_tracking(self, operation_name):
        """
        Start tracking latency for an operation
        """
        return time.time(), operation_name
        
    def end_tracking(self, tracking_info):
        """
        End tracking and record latency
        """
        start_time, operation_name = tracking_info
        latency = time.time() - start_time
        self.latencies[operation_name].append(latency)
        return latency
        
    def record_latency(self, operation_name, latency):
        """
        Record latency directly
        """
        self.latencies[operation_name].append(latency)
        
    def get_stats(self, operation_name):
        """
        Get latency statistics for an operation
        """
        values = self.latencies.get(operation_name, [])
        if not values:
            return {"count": 0, "avg": 0, "min": 0, "max": 0, "p95": 0, "p99": 0}
            
        sorted_values = sorted(values)
        return {
            "count": len(values),
            "avg": sum(values) / len(values),
            "min": sorted_values[0],
            "max": sorted_values[-1],
            "p95": sorted_values[int(len(sorted_values) * 0.95)],
            "p99": sorted_values[int(len(sorted_values) * 0.99)]
        }
        
    def get_all_stats(self):
        """
        Get statistics for all operations
        """
        return {name: self.get_stats(name) for name in self.latencies}