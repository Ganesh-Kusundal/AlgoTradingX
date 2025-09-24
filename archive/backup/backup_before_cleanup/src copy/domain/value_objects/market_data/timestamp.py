#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Timestamp value object."""

from datetime import datetime
from typing import Union

class Timestamp:
    """Immutable timestamp value object."""
    
    def __init__(self, value: Union[datetime, str]):
        """Initialize timestamp."""
        if isinstance(value, str):
            self._value = datetime.fromisoformat(value.replace('Z', '+00:00'))
        elif isinstance(value, datetime):
            self._value = value
        else:
            raise ValueError(f"Invalid timestamp value: {value}")
    
    @property
    def value(self) -> datetime:
        """Get datetime value."""
        return self._value
    
    def __str__(self) -> str:
        return self._value.strftime("%Y-%m-%d %H:%M:%S")
    
    def __repr__(self) -> str:
        return f"Timestamp({self._value.isoformat()})"
    
    def __eq__(self, other) -> bool:
        if isinstance(other, Timestamp):
            return self._value == other._value
        return False
    
    def __hash__(self) -> int:
        return hash(self._value)