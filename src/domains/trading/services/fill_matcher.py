#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fill Matcher Service

Match fills to orders (idempotent)
"""

class FillMatcher:
    def match_fill_to_order(self, fill, order):
        """
        Match fill to order with idempotent processing
        """
        # Implementation here
        pass
        
    def is_duplicate_fill(self, fill, existing_fills):
        """
        Check if fill is a duplicate based on execution_id
        """
        # Implementation here
        pass