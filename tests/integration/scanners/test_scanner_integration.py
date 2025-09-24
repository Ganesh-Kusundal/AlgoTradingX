#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scanner Integration Tests

Integration tests for scanner system components.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import date, datetime
from decimal import Decimal

from src.application.services.scanning.scanner_application_service import ScannerApplicationService
from src.infrastructure.adapters.scanners.volume_spike_scanner import VolumeSpikeScanner
from src.infrastructure.adapters.scanners.support_resistance_scanner import SupportResistanceScanner
from src.infrastructure.registry.scanning.scanner_registry import ScannerRegistry
from src.domain.interfaces.scanning import ScanCriteria, ScanResult
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.portfolio.quantity import Quantity

class TestScannerIntegration:
    """Test scanner system integration."""
    
    def setup_method(self):
        """Set up test fixtures before each test method."""
        # Create mock dependencies
        self.mock_scanner_port = Mock()
        self.mock_registry_port = Mock()
        self.mock_market_data_service = Mock()
        
        # Create application service
        self.scanner_app_service = ScannerApplicationService(
            scanner_port=self.mock_scanner_port,
            registry_port=self.mock_registry_port,
            market_data_service=self.mock_market_data_service
        )
        
        # Create scanner registry
        self.scanner_registry = ScannerRegistry()
        
    def test_scanner_registry_registration(self):
        """Test scanner registration in registry."""
        # Create mock scanner
        mock_scanner = Mock(spec=VolumeSpikeScanner)
        mock_scanner.scanner_type = "volume_spike"
        mock_scanner.get_scanner_metadata.return_value = {
            "description": "Volume spike scanner",
            "category": "volume",
            "enabled": True
        }
        
        # Register scanner
        success = self.scanner_registry.register_scanner(mock_scanner)
        assert success == True
        
        # Check if scanner is registered
        is_registered = self.scanner_registry.is_scanner_registered("volume_spike")
        assert is_registered == True
        
        # Get scanner
        retrieved_scanner = self.scanner_registry.get_scanner("volume_spike")
        assert retrieved_scanner == mock_scanner
        
    def test_scanner_registry_unregistration(self):
        """Test scanner unregistration from registry."""
        # Create and register mock scanner
        mock_scanner = Mock(spec=VolumeSpikeScanner)
        mock_scanner.scanner_type = "volume_spike"
        mock_scanner.get_scanner_metadata.return_value = {
            "description": "Volume spike scanner",
            "category": "volume",
            "enabled": True
        }
        
        self.scanner_registry.register_scanner(mock_scanner)
        
        # Unregister scanner
        success = self.scanner_registry.unregister_scanner("volume_spike")
        assert success == True
        
        # Check if scanner is unregistered
        is_registered = self.scanner_registry.is_scanner_registered("volume_spike")
        assert is_registered == False
        
    def test_scanner_application_service_single_scan(self):
        """Test single scanner execution through application service."""
        # Setup mock scanner registry
        mock_scanner = Mock(spec=VolumeSpikeScanner)
        mock_scanner.scanner_type = "volume_spike"
        
        self.mock_registry_port.is_scanner_registered.return_value = True
        self.mock_scanner_port.validate_scan_criteria.return_value = True
        
        # Create mock results
        mock_result = Mock(spec=ScanResult)
        mock_result.get_quality_score.return_value = Decimal('0.85')
        mock_result.signal_strength = Decimal('0.9')
        mock_result.confidence = Decimal('0.8')
        mock_result.risk_score = Decimal('0.3')
        
        self.mock_scanner_port.execute_scan.return_value = [mock_result]
        
        # Create scan criteria
        criteria = ScanCriteria(
            symbols=[Symbol(value="RELIANCE-EQ")],
            scan_date=date.today()
        )
        
        # Execute single scan
        results = self.scanner_app_service.execute_single_scan("volume_spike", criteria)
        
        # Verify results
        assert len(results) == 1
        assert results[0] == mock_result
        
        # Verify mock calls
        self.mock_registry_port.is_scanner_registered.assert_called_once_with("volume_spike")
        self.mock_scanner_port.validate_scan_criteria.assert_called_once()
        self.mock_scanner_port.execute_scan.assert_called_once()
        
    def test_scanner_application_service_multi_scanner_scan(self):
        """Test multi-scanner execution through application service."""
        # Setup mock scanner registry
        self.mock_registry_port.is_scanner_registered.return_value = True
        
        # Create mock results for two scanners
        mock_result1 = Mock(spec=ScanResult)
        mock_result1.get_quality_score.return_value = Decimal('0.85')
        mock_result1.signal_strength = Decimal('0.9')
        mock_result1.confidence = Decimal('0.8')
        mock_result1.risk_score = Decimal('0.3')
        
        mock_result2 = Mock(spec=ScanResult)
        mock_result2.get_quality_score.return_value = Decimal('0.75')
        mock_result2.signal_strength = Decimal('0.8')
        mock_result2.confidence = Decimal('0.7')
        mock_result2.risk_score = Decimal('0.4')
        
        scanner_results = {
            "volume_spike": [mock_result1],
            "support_resistance": [mock_result2]
        }
        
        self.mock_scanner_port.execute_multi_scanner_scan.return_value = scanner_results
        
        # Create scan criteria
        criteria = ScanCriteria(
            symbols=[Symbol(value="RELIANCE-EQ")],
            scan_date=date.today()
        )
        
        # Execute multi-scanner scan
        results = self.scanner_app_service.execute_multi_scanner_scan(
            ["volume_spike", "support_resistance"], criteria)
            
        # Verify results
        assert len(results) == 2
        assert "volume_spike" in results
        assert "support_resistance" in results
        assert len(results["volume_spike"]) == 1
        assert len(results["support_resistance"]) == 1
        
        # Verify mock calls
        assert self.mock_registry_port.is_scanner_registered.call_count == 2
        self.mock_scanner_port.execute_multi_scanner_scan.assert_called_once()
        
    def test_scanner_application_service_consolidated_results(self):
        """Test consolidated results from multiple scanners."""
        # Create mock results with same symbol
        mock_result1 = Mock(spec=ScanResult)
        mock_result1.symbol.value = "RELIANCE-EQ"
        mock_result1.get_quality_score.return_value = Decimal('0.85')
        mock_result1.signal_strength = Decimal('0.9')
        mock_result1.confidence = Decimal('0.8')
        mock_result1.risk_score = Decimal('0.3')
        mock_result1.scanner_type = "volume_spike"
        
        mock_result2 = Mock(spec=ScanResult)
        mock_result2.symbol.value = "RELIANCE-EQ"  # Same symbol
        mock_result2.get_quality_score.return_value = Decimal('0.75')
        mock_result2.signal_strength = Decimal('0.8')
        mock_result2.confidence = Decimal('0.7')
        mock_result2.risk_score = Decimal('0.4')
        mock_result2.scanner_type = "support_resistance"
        
        # Different symbol
        mock_result3 = Mock(spec=ScanResult)
        mock_result3.symbol.value = "TCS-EQ"
        mock_result3.get_quality_score.return_value = Decimal('0.90')
        mock_result3.signal_strength = Decimal('0.95')
        mock_result3.confidence = Decimal('0.85')
        mock_result3.risk_score = Decimal('0.2')
        mock_result3.scanner_type = "volume_spike"
        
        scanner_results = {
            "volume_spike": [mock_result1, mock_result3],
            "support_resistance": [mock_result2]
        }
        
        # Get consolidated results (should deduplicate by symbol)
        consolidated = self.scanner_app_service.get_consolidated_results(
            scanner_results, max_results=10)
            
        # Should have 2 unique symbols (RELIANCE-EQ and TCS-EQ)
        # RELIANCE-EQ should have higher quality score (0.90 vs 0.85)
        assert len(consolidated) == 2
        
        # First result should be TCS-EQ (higher quality score)
        assert consolidated[0].symbol.value == "TCS-EQ"
        assert consolidated[0].get_quality_score() == Decimal('0.90')
        
        # Second result should be RELIANCE-EQ
        assert consolidated[1].symbol.value == "RELIANCE-EQ"
        # Higher of the two quality scores for RELIANCE-EQ
        assert consolidated[1].get_quality_score() == max(Decimal('0.85'), Decimal('0.75'))
        
    def test_scanner_application_service_status(self):
        """Test scanner status retrieval."""
        # Setup mock responses
        self.mock_registry_port.get_scanner_health_status.return_value = {
            "volume_spike": {"status": "HEALTHY"},
            "support_resistance": {"status": "HEALTHY"}
        }
        
        self.mock_registry_port.get_scanner_metadata.return_value = [
            {"name": "volume_spike", "description": "Volume spike scanner"},
            {"name": "support_resistance", "description": "Support/resistance scanner"}
        ]
        
        self.mock_scanner_port.get_available_scanners.return_value = ["volume_spike", "support_resistance"]
        
        # Get status
        status = self.scanner_app_service.get_scanner_status()
        
        # Verify status structure
        assert "available_scanners" in status
        assert "health_status" in status
        assert "scanner_metadata" in status
        assert "total_scanners" in status
        
        assert status["total_scanners"] == 2
        assert "volume_spike" in status["available_scanners"]
        assert "support_resistance" in status["available_scanners"]
        
    def test_scanner_application_service_configuration_validation(self):
        """Test scan configuration validation."""
        # Setup mock responses
        self.mock_registry_port.is_scanner_registered.return_value = True
        self.mock_scanner_port.validate_scan_criteria.return_value = True
        
        # Create scan criteria
        criteria = ScanCriteria(
            symbols=[Symbol(value="RELIANCE-EQ")],
            scan_date=date.today()
        )
        
        # Validate configuration
        validation_result = self.scanner_app_service.validate_scan_configuration(
            "volume_spike", criteria)
            
        # Verify validation result structure
        assert "is_valid" in validation_result
        assert "scanner_available" in validation_result
        assert "criteria_valid" in validation_result
        assert "data_available" in validation_result
        assert "issues" in validation_result
        
        # Should be valid
        assert validation_result["is_valid"] == True
        assert validation_result["scanner_available"] == True
        assert validation_result["criteria_valid"] == True
        assert validation_result["data_available"] == True
        assert len(validation_result["issues"]) == 0