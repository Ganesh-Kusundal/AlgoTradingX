#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Data Access Ports

Application-level interfaces for data access operations.
Define contracts for what data the application layer needs.
"""

from .market_data_port import MarketDataPort

__all__ = [
    'MarketDataPort'
]

