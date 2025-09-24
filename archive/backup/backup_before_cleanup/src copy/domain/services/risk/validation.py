#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Input validation for the trading system."""

from typing import Any, Dict, List, Optional, Union, Type, Callable
from datetime import datetime
import re
from decimal import Decimal
from functools import wraps
from .exceptions import ValidationError
from .financial import Money

class Validator:
    """Base class for validators."""
    def __init__(self, field_name: str):
        self.field_name = field_name
        
    def validate(self, value: Any) -> None:
        """
        Validate a value.
        
        Args:
            value: Value to validate
            
        Raises:
            ValidationError if validation fails
        """
        raise NotImplementedError

class Required(Validator):
    """Validator that ensures a value is present."""
    def validate(self, value: Any) -> None:
        if value is None:
            raise ValidationError(
                f"Field {self.field_name} is required",
                self.field_name,
                value
            )

class TypeValidator(Validator):
    """Validator that ensures correct type."""
    def __init__(self, field_name: str, expected_type: Union[Type, tuple]):
        super().__init__(field_name)
        self.expected_type = expected_type
        
    def validate(self, value: Any) -> None:
        if not isinstance(value, self.expected_type):
            raise ValidationError(
                f"Field {self.field_name} must be of type {self.expected_type}",
                self.field_name,
                value
            )

class RangeValidator(Validator):
    """Validator for numeric ranges."""
    def __init__(self, field_name: str, min_value: Optional[Union[int, float]] = None,
                 max_value: Optional[Union[int, float]] = None):
        super().__init__(field_name)
        self.min_value = min_value
        self.max_value = max_value
        
    def validate(self, value: Any) -> None:
        if self.min_value is not None and value < self.min_value:
            raise ValidationError(
                f"Field {self.field_name} must be >= {self.min_value}",
                self.field_name,
                value
            )
        if self.max_value is not None and value > self.max_value:
            raise ValidationError(
                f"Field {self.field_name} must be <= {self.max_value}",
                self.field_name,
                value
            )

class DateValidator(Validator):
    """Validator for dates."""
    def __init__(self, field_name: str, format: str = '%Y-%m-%d'):
        super().__init__(field_name)
        self.format = format
        
    def validate(self, value: str) -> None:
        try:
            if isinstance(value, str):
                datetime.strptime(value, self.format)
            elif not isinstance(value, datetime):
                raise ValueError("Invalid date format")
        except ValueError:
            raise ValidationError(
                f"Field {self.field_name} must be a valid date in format {self.format}",
                self.field_name,
                value
            )

class RegexValidator(Validator):
    """Validator using regex pattern."""
    def __init__(self, field_name: str, pattern: str):
        super().__init__(field_name)
        self.pattern = re.compile(pattern)
        
    def validate(self, value: str) -> None:
        if not self.pattern.match(value):
            raise ValidationError(
                f"Field {self.field_name} must match pattern {self.pattern.pattern}",
                self.field_name,
                value
            )

class MoneyValidator(Validator):
    """Validator for monetary amounts."""
    def __init__(self, field_name: str, min_value: Optional[Union[Decimal, float]] = None,
                 max_value: Optional[Union[Decimal, float]] = None,
                 currency: Optional[str] = None):
        super().__init__(field_name)
        self.min_value = Decimal(str(min_value)) if min_value is not None else None
        self.max_value = Decimal(str(max_value)) if max_value is not None else None
        self.currency = currency
        
    def validate(self, value: Money) -> None:
        if not isinstance(value, Money):
            raise ValidationError(
                f"Field {self.field_name} must be a Money instance",
                self.field_name,
                value
            )
        
        if self.currency and value.currency != self.currency:
            raise ValidationError(
                f"Field {self.field_name} must be in currency {self.currency}",
                self.field_name,
                value
            )
            
        if self.min_value is not None and value.amount < self.min_value:
            raise ValidationError(
                f"Field {self.field_name} must be >= {self.min_value}",
                self.field_name,
                value
            )
            
        if self.max_value is not None and value.amount > self.max_value:
            raise ValidationError(
                f"Field {self.field_name} must be <= {self.max_value}",
                self.field_name,
                value
            )

def validate_input(**validators: Dict[str, Union[Validator, List[Validator]]]):
    """
    Decorator for input validation.
    
    Example:
        @validate_input(
            symbol=TypeValidator('symbol', str),
            quantity=RangeValidator('quantity', min_value=0)
        )
        def create_order(symbol: str, quantity: int):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Get function argument names
            from inspect import signature
            sig = signature(func)
            bound_args = sig.bind(*args, **kwargs)
            bound_args.apply_defaults()
            
            # Validate each argument
            for param_name, param_value in bound_args.arguments.items():
                if param_name in validators:
                    rule = validators[param_name]
                    rules: List[Validator] = rule if isinstance(rule, list) else [rule]
                    for validator in rules:
                        validator.validate(param_value)
            
            return func(*args, **kwargs)
        return wrapper
    return decorator

# Example usage:
@validate_input(
    symbol=TypeValidator('symbol', str),
    quantity=RangeValidator('quantity', min_value=1),
    price=MoneyValidator('price', min_value=0)
)
def create_order(symbol: str, quantity: int, price: Money) -> None:
    """Example function with validation."""
    pass  # Implementation would go here