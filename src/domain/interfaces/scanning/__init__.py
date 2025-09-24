#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Domain Scanner Interfaces

Pure domain interfaces for market scanning functionality.
NO implementation details - only contracts and abstractions.
"""

from .scanner_interface import IMarketScanner
from .scan_criteria import ScanCriteria  
from .scan_result import ScanResult

__all__ = [
    'IMarketScanner',
    'ScanCriteria',
    'ScanResult'
]

