#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Data Validator Service

Tick size, lot size, timestamp validation
"""

class DataValidator:
    def validate_tick_size(self, price, tick_size):
        """
        Validate that price is a multiple of tick_size
        """
        # Implementation here
        pass
        
    def validate_lot_size(self, quantity, lot_size):
        """
        Validate that quantity is a multiple of lot_size
        """
        # Implementation here
        pass
        
    def validate_timestamp(self, timestamp, session_calendar):
        """
        Validate that timestamp falls within trading session
        """
        # Implementation here
        pass