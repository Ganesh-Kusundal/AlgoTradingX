#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Symbol Value Object

Represents a trading symbol with validation and business rules.
Immutable value object following DDD principles.
"""

from dataclasses import dataclass
from typing import ClassVar, Set, List, Union
import re


@dataclass(frozen=True)
class Symbol:
    """
    Trading symbol value object.
    
    Encapsulates symbol validation rules and provides type safety
    for symbol operations throughout the application.
    
    Examples:
        >>> symbol = Symbol("AAPL")
        >>> symbol.value
        'AAPL'
        >>> symbol.is_valid()
        True
    """
    
    value: str
    
    # Class-level validation rules
    MIN_LENGTH: ClassVar[int] = 1
    MAX_LENGTH: ClassVar[int] = 12
    VALID_PATTERN: ClassVar[re.Pattern] = re.compile(r'^[A-Z0-9._-]+$')
    
    # Common invalid symbols to reject
    INVALID_SYMBOLS: ClassVar[Set[str]] = {
        '', 'NULL', 'NONE', 'UNKNOWN', 'TEST', 'DUMMY'
    }
    
    def __post_init__(self):
        """Validate symbol on creation."""
        if not self.is_valid():
            raise ValueError(f"Invalid symbol: '{self.value}'. {self._get_validation_error()}")
    
    def is_valid(self) -> bool:
        """
        Check if symbol is valid according to business rules.
        
        Returns:
            True if symbol is valid, False otherwise
        """
        if not isinstance(self.value, str):
            return False
            
        # Check length constraints
        if not (self.MIN_LENGTH <= len(self.value) <= self.MAX_LENGTH):
            return False
            
        # Check pattern (alphanumeric, dots, underscores, hyphens)
        if not self.VALID_PATTERN.match(self.value):
            return False
            
        # Check against invalid symbols list
        if self.value.upper() in self.INVALID_SYMBOLS:
            return False
            
        return True
    
    def _get_validation_error(self) -> str:
        """Get detailed validation error message."""
        if not isinstance(self.value, str):
            return "Symbol must be a string"
            
        if len(self.value) < self.MIN_LENGTH:
            return f"Symbol too short (minimum {self.MIN_LENGTH} characters)"
            
        if len(self.value) > self.MAX_LENGTH:
            return f"Symbol too long (maximum {self.MAX_LENGTH} characters)"
            
        if not self.VALID_PATTERN.match(self.value):
            return "Symbol contains invalid characters (only A-Z, 0-9, ., _, - allowed)"
            
        if self.value.upper() in self.INVALID_SYMBOLS:
            return f"'{self.value}' is not allowed as a symbol"
            
        return "Unknown validation error"
    
    def normalized(self) -> 'Symbol':
        """
        Return normalized version of symbol (uppercase).
        
        Returns:
            New Symbol instance with normalized value
        """
        return Symbol(self.value.upper())
    
    def __str__(self) -> str:
        """String representation."""
        return self.value
    
    def __repr__(self) -> str:
        """Developer representation."""
        return f"Symbol('{self.value}')"
    
    def __eq__(self, other) -> bool:
        """Equality comparison (case-insensitive)."""
        if isinstance(other, Symbol):
            return self.value.upper() == other.value.upper()
        elif isinstance(other, str):
            return self.value.upper() == other.upper()
        return False
    
    def __hash__(self) -> int:
        """Hash for use in sets/dicts (case-insensitive)."""
        return hash(self.value.upper())
    
    def __lt__(self, other) -> bool:
        """Less than comparison for sorting."""
        if isinstance(other, Symbol):
            return self.value.upper() < other.value.upper()
        elif isinstance(other, str):
            return self.value.upper() < other.upper()
        return NotImplemented


class SymbolList:
    """
    Collection of symbols with validation and utility methods.
    
    Provides convenient operations on multiple symbols while maintaining
    type safety and validation.
    """
    
    def __init__(self, symbols: List[Union[str, 'Symbol']]):
        """
        Initialize symbol list with validation.
        
        Args:
            symbols: List of symbol strings or Symbol objects
            
        Raises:
            ValueError: If any symbol is invalid
        """
        self._symbols = []
        for symbol in symbols:
            if isinstance(symbol, str):
                self._symbols.append(Symbol(symbol))
            elif isinstance(symbol, Symbol):
                self._symbols.append(symbol)
            else:
                raise ValueError(f"Invalid symbol type: {type(symbol)}")
    
    def __iter__(self):
        """Iterate over symbols."""
        return iter(self._symbols)
    
    def __len__(self) -> int:
        """Number of symbols."""
        return len(self._symbols)
    
    def __getitem__(self, index) -> Symbol:
        """Get symbol by index."""
        return self._symbols[index]
    
    def __contains__(self, symbol: Union[str, 'Symbol']) -> bool:
        """Check if symbol is in the list."""
        if isinstance(symbol, str):
            symbol = Symbol(symbol)
        return symbol in self._symbols
    
    def to_strings(self) -> List[str]:
        """Convert to list of string values."""
        return [symbol.value for symbol in self._symbols]
    
    def normalized(self) -> 'SymbolList':
        """Return normalized version (all uppercase)."""
        return SymbolList([symbol.normalized() for symbol in self._symbols])
    
    def unique(self) -> 'SymbolList':
        """Return list with duplicate symbols removed."""
        seen = set()
        unique_symbols = []
        for symbol in self._symbols:
            normalized = symbol.normalized()
            if normalized not in seen:
                seen.add(normalized)
                unique_symbols.append(symbol)
        return SymbolList(unique_symbols)
    
    def sorted(self) -> 'SymbolList':
        """Return sorted list of symbols."""
        return SymbolList(sorted(self._symbols))
    
    def filter_valid(self) -> 'SymbolList':
        """Return list with only valid symbols."""
        return SymbolList([symbol for symbol in self._symbols if symbol.is_valid()])
    
    def __repr__(self) -> str:
        """Developer representation."""
        return f"SymbolList({[symbol.value for symbol in self._symbols]})"


# Convenience functions for common operations
def create_symbol(value: str) -> Symbol:
    """
    Create a Symbol with validation.
    
    Args:
        value: Symbol string value
        
    Returns:
        Validated Symbol instance
        
    Raises:
        ValueError: If symbol is invalid
    """
    return Symbol(value)


def create_symbol_list(symbols: List[str]) -> SymbolList:
    """
    Create a SymbolList from string values.
    
    Args:
        symbols: List of symbol strings
        
    Returns:
        Validated SymbolList instance
        
    Raises:
        ValueError: If any symbol is invalid
    """
    return SymbolList(symbols)


def is_valid_symbol(value: str) -> bool:
    """
    Check if a string is a valid symbol without creating the object.
    
    Args:
        value: Symbol string to validate
        
    Returns:
        True if valid, False otherwise
    """
    try:
        Symbol(value)
        return True
    except ValueError:
        return False