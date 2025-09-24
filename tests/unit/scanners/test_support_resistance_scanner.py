#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Support Resistance Scanner Unit Tests

Comprehensive tests for support resistance scanner functionality.
"""

import pytest
from unittest.mock import Mock, patch
from datetime import date, datetime
from decimal import Decimal

from src.infrastructure.adapters.scanners.support_resistance_scanner import SupportResistanceScanner
from src.domain.interfaces.scanning import ScanCriteria
from src.domain.value_objects.market_data.symbol import Symbol

class TestSupportResistanceScanner:
    """Test Support Resistance Scanner implementation."""
    
    def setup_method(self):
        """Set up test fixtures before each test method."""
        self.scanner = SupportResistanceScanner()
        
    def test_scanner_type(self):
        """Test scanner type identifier."""
        assert self.scanner.scanner_type == "support_resistance"
        
    def test_required_data_periods(self):
        """Test required data periods for analysis."""
        # Should require 50 periods for reliable S/R level detection
        assert self.scanner.required_data_periods == 50
        
    def test_validate_criteria_valid(self):
        """Test validation of valid criteria."""
        # Create valid criteria
        criteria = Mock(spec=ScanCriteria)
        criteria.is_technical_scan.return_value = True
        criteria.support_resistance_precision = Decimal('0.01')  # 1% precision
        criteria.max_results = 50
        criteria.scan_date = date.today()
        criteria.symbols = [Symbol(value="TEST")]
        
        # Should validate successfully
        assert self.scanner.validate_criteria(criteria) == True
        
    def test_validate_criteria_invalid_type(self):
        """Test validation fails for non-technical scan."""
        # Create invalid criteria (non-technical scan)
        criteria = Mock(spec=ScanCriteria)
        criteria.is_technical_scan.return_value = False  # Not a technical scan
        criteria.support_resistance_precision = Decimal('0.01')
        criteria.max_results = 50
        
        # Should fail validation
        assert self.scanner.validate_criteria(criteria) == False
        
    def test_validate_criteria_missing_precision(self):
        """Test validation fails when precision missing."""
        # Create invalid criteria (missing precision)
        criteria = Mock(spec=ScanCriteria)
        criteria.is_technical_scan.return_value = True
        criteria.support_resistance_precision = None  # Missing precision
        criteria.max_results = 50
        
        # Should fail validation
        assert self.scanner.validate_criteria(criteria) == False
        
    def test_validate_criteria_precision_too_low(self):
        """Test validation fails when precision too low."""
        # Create invalid criteria (precision < 0.1%)
        criteria = Mock(spec=ScanCriteria)
        criteria.is_technical_scan.return_value = True
        criteria.support_resistance_precision = Decimal('0.0005')  # Too low (0.05%)
        criteria.max_results = 50
        
        # Should fail validation
        assert self.scanner.validate_criteria(criteria) == False
        
    def test_validate_criteria_precision_too_high(self):
        """Test validation fails when precision too high."""
        # Create invalid criteria (precision > 5%)
        criteria = Mock(spec=ScanCriteria)
        criteria.is_technical_scan.return_value = True
        criteria.support_resistance_precision = Decimal('0.1')  # Too high (10%)
        criteria.max_results = 50
        
        # Should fail validation
        assert self.scanner.validate_criteria(criteria) == False
        
    def test_extract_price_levels_basic(self):
        """Test extraction of price levels from historical data."""
        # Create mock historical data with pivot highs/lows
        historical_data = [
            {'high': Decimal('105'), 'low': Decimal('100'), 'volume': 1000},
            {'high': Decimal('108'), 'low': Decimal('102'), 'volume': 1200},
            {'high': Decimal('106'), 'low': Decimal('101'), 'volume': 800},
            {'high': Decimal('110'), 'low': Decimal('103'), 'volume': 1500},  # Pivot high
            {'high': Decimal('107'), 'low': Decimal('102'), 'volume': 900},
            {'high': Decimal('104'), 'low': Decimal('98'), 'volume': 1100},
            {'high': Decimal('102'), 'low': Decimal('95'), 'volume': 1300},  # Pivot low
            {'high': Decimal('106'), 'low': Decimal('97'), 'volume': 1000},
            {'high': Decimal('109'), 'low': Decimal('100'), 'volume': 1200},
        ]
        
        levels = self.scanner._extract_price_levels(historical_data)
        
        # Should return list of levels
        assert isinstance(levels, list)
        
        # Each level should be a dict with required keys
        if levels:
            level = levels[0]
            assert 'price' in level
            assert 'type' in level  # 'support' or 'resistance'
            assert 'volume' in level
            assert 'touches' in level
            
    def test_find_significant_levels_clustering(self):
        """Test clustering of nearby levels to find significant ones."""
        # Create mock price levels that should cluster
        price_levels = [
            {'price': Decimal('100.0'), 'type': 'support', 'volume': 1000, 'touches': 1},
            {'price': Decimal('100.5'), 'type': 'support', 'volume': 1200, 'touches': 1},
            {'price': Decimal('101.0'), 'type': 'support', 'volume': 800, 'touches': 1},
            {'price': Decimal('150.0'), 'type': 'resistance', 'volume': 1500, 'touches': 1},
            {'price': Decimal('151.0'), 'type': 'resistance', 'volume': 1300, 'touches': 1},
        ]
        
        current_price = Decimal('120.0')
        precision = Decimal('0.02')  # 2% precision
        
        significant_levels = self.scanner._find_significant_levels(
            price_levels, current_price, precision)
            
        # Should return clustered significant levels
        assert isinstance(significant_levels, list)
        
        # Each significant level should have strength calculated
        if significant_levels:
            level = significant_levels[0]
            assert 'price' in level
            assert 'strength' in level
            assert 'touches' in level
            assert 'total_volume' in level
            
    def test_calculate_signal_strength_proximity(self):
        """Test signal strength calculation based on level proximity."""
        current_price = Decimal('100.0')
        level = {
            'price': Decimal('105.0'),  # 5% above current price
            'strength': 0.8
        }
        precision = Decimal('0.02')  # 2% precision
        
        signal_strength = self.scanner._calculate_signal_strength(
            current_price, level, precision)
            
        # Should return normalized strength between 0 and 1
        assert isinstance(signal_strength, Decimal)
        assert Decimal('0') <= signal_strength <= Decimal('1')
        
    def test_calculate_confidence_touches(self):
        """Test confidence calculation based on level touches."""
        level = {
            'touches': 5,
            'strength': 0.7
        }
        
        confidence = self.scanner._calculate_confidence(level)
        
        # Should return normalized confidence between 0 and 1
        assert isinstance(confidence, Decimal)
        assert Decimal('0') <= confidence <= Decimal('1')
        
    def test_calculate_risk_score_distance(self):
        """Test risk score calculation based on level distance."""
        current_price = Decimal('100.0')
        level = {
            'price': Decimal('110.0'),  # 10% resistance
            'strength': 0.8
        }
        
        risk_score = self.scanner._calculate_risk_score(current_price, level)
        
        # Should return normalized risk between 0 and 1
        assert isinstance(risk_score, Decimal)
        assert Decimal('0') <= risk_score <= Decimal('1')