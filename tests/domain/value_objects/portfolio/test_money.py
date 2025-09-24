#!/usr/bin/env python3
"""
Money Value Object Tests - Accurate Tests for Current Implementation
"""

import pytest
from decimal import Decimal

from src.domain.value_objects.portfolio.money import Money


class TestMoney:
    """Test Money value object with current implementation."""
    
    def test_money_creation(self):
        """Test money creation with valid value."""
        # Arrange & Act
        money = Money(value=Decimal('1000.50'))
        
        # Assert
        assert money.value == Decimal('1000.50')
    
    def test_money_creation_with_int(self):
        """Test money creation with integer value."""
        # Arrange & Act
        money = Money(value=1000)
        
        # Assert
        assert money.value == Decimal('1000')
    
    def test_money_creation_with_string(self):
        """Test money creation with string value."""
        # Arrange & Act
        money = Money(value="1000.50")
        
        # Assert
        assert money.value == Decimal('1000.50')
    
    def test_money_negative_value_validation(self):
        """Test that negative values are rejected."""
        # Act & Assert
        with pytest.raises(ValueError, match="Money value cannot be negative"):
            Money(value=Decimal('-100'))
    
    def test_money_too_large_value_validation(self):
        """Test that unreasonably large values are rejected."""
        # Act & Assert
        with pytest.raises(ValueError, match="Money value seems unreasonably large"):
            Money(value=Decimal('1000000000'))
    
    def test_money_zero_value(self):
        """Test that zero value is allowed."""
        # Arrange & Act
        money = Money(value=Decimal('0'))
        
        # Assert
        assert money.value == Decimal('0')
    
    def test_money_string_representation(self):
        """Test money string representation."""
        # Arrange
        money = Money(value=Decimal('1000.50'))
        
        # Act
        string_repr = str(money)
        
        # Assert
        assert string_repr == "$1000.50"
    
    def test_money_addition(self):
        """Test money addition."""
        # Arrange
        money1 = Money(value=Decimal('1000'))
        money2 = Money(value=Decimal('500'))
        
        # Act
        result = money1 + money2
        
        # Assert
        assert result.value == Decimal('1500')
    
    def test_money_subtraction(self):
        """Test money subtraction."""
        # Arrange
        money1 = Money(value=Decimal('1000'))
        money2 = Money(value=Decimal('300'))
        
        # Act
        result = money1 - money2
        
        # Assert
        assert result.value == Decimal('700')
    
    def test_money_multiplication(self):
        """Test money multiplication."""
        # Arrange
        money = Money(value=Decimal('1000'))
        
        # Act
        result = money * Decimal('1.5')
        
        # Assert
        assert result.value == Decimal('1500')
    
    def test_money_division(self):
        """Test money division."""
        # Arrange
        money = Money(value=Decimal('1000'))
        
        # Act
        result = money / Decimal('2')
        
        # Assert
        assert result.value == Decimal('500')
    
    def test_money_comparison(self):
        """Test money comparison operations."""
        # Arrange
        money1 = Money(value=Decimal('1000'))
        money2 = Money(value=Decimal('1000'))
        money3 = Money(value=Decimal('1500'))
        
        # Act & Assert
        assert money1 == money2
        assert money1 != money3
        assert money1 < money3
        assert money3 > money1
        assert money1 <= money2
        assert money1 >= money2
    
    def test_money_mutability(self):
        """Test that money value object can be modified."""
        # Arrange
        money = Money(value=Decimal('1000'))
        original_value = money.value
        
        # Act - Modify the value
        money.value = Decimal('2000')
        
        # Assert
        assert money.value == Decimal('2000')
        assert money.value != original_value
    
    def test_money_rounding(self):
        """Test money with decimal precision."""
        # Arrange & Act
        money = Money(value=Decimal('1000.123456'))
        
        # Assert
        assert money.value == Decimal('1000.123456')
    
    def test_money_maximum_allowed_value(self):
        """Test maximum allowed money value."""
        # Arrange & Act
        money = Money(value=Decimal('999999999.99'))
        
        # Assert
        assert money.value == Decimal('999999999.99')
    
    def test_money_just_over_maximum(self):
        """Test value just over maximum is rejected."""
        # Act & Assert
        with pytest.raises(ValueError, match="Money value seems unreasonably large"):
            Money(value=Decimal('1000000000.00'))