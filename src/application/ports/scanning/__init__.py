#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Application Scanning Ports

Application-level interfaces for scanner services.
Define contracts between use cases and external adapters.
"""

from .scanner_port import ScannerPort
from .scanner_registry_port import ScannerRegistryPort

__all__ = [
    'ScannerPort',
    'ScannerRegistryPort'
]

