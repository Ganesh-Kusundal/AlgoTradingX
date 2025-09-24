#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Metrics Collector Implementation

Performance + business metrics
"""

import time
from collections import defaultdict

class MetricsCollector:
    def __init__(self):
        self.metrics = defaultdict(list)
        self.counters = defaultdict(int)
        self.gauges = {}
        
    def increment_counter(self, name, value=1, tags=None):
        """
        Increment a counter metric
        """
        self.counters[name] += value
        if tags:
            # Store tagged metrics separately
            tagged_name = f"{name}.{self._tags_to_string(tags)}"
            self.counters[tagged_name] += value
            
    def set_gauge(self, name, value, tags=None):
        """
        Set a gauge metric
        """
        self.gauges[name] = value
        if tags:
            tagged_name = f"{name}.{self._tags_to_string(tags)}"
            self.gauges[tagged_name] = value
            
    def record_timing(self, name, duration, tags=None):
        """
        Record a timing metric
        """
        self.metrics[name].append(duration)
        if tags:
            tagged_name = f"{name}.{self._tags_to_string(tags)}"
            self.metrics[tagged_name].append(duration)
            
    def get_counter(self, name):
        """
        Get counter value
        """
        return self.counters.get(name, 0)
        
    def get_gauge(self, name):
        """
        Get gauge value
        """
        return self.gauges.get(name, 0)
        
    def get_timing_stats(self, name):
        """
        Get timing statistics
        """
        values = self.metrics.get(name, [])
        if not values:
            return {"count": 0, "avg": 0, "min": 0, "max": 0}
            
        return {
            "count": len(values),
            "avg": sum(values) / len(values),
            "min": min(values),
            "max": max(values)
        }
        
    def _tags_to_string(self, tags):
        """
        Convert tags dict to string
        """
        return ".".join([f"{k}_{v}" for k, v in sorted(tags.items())])
        
    def report(self):
        """
        Generate metrics report
        """
        report = {
            "counters": dict(self.counters),
            "gauges": dict(self.gauges),
            "timings": {name: self.get_timing_stats(name) for name in self.metrics}
        }
        return report