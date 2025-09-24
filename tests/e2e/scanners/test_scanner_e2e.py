#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scanner End-to-End Tests

Complete end-to-end tests for scanner workflows.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import date, datetime
from decimal import Decimal
import uuid

from src.application.services.scanning.scanner_application_service import ScannerApplicationService
from src.infrastructure.adapters.scanners.volume_spike_scanner import VolumeSpikeScanner
from src.infrastructure.adapters.scanners.support_resistance_scanner import SupportResistanceScanner
from src.infrastructure.registry.scanning.scanner_registry import ScannerRegistry
from src.domain.interfaces.scanning import ScanCriteria, ScanResult
from src.domain.value_objects.market_data.symbol import Symbol
from src.domain.value_objects.portfolio.price import Price
from src.domain.value_objects.portfolio.quantity import Quantity
from src.domain.value_objects.portfolio.money import Money

class TestScannerEndToEnd:
    """Test complete scanner workflows end-to-end."""
    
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
        
    def test_complete_single_scanner_workflow(self):
        """Test complete single scanner workflow from start to finish."""
        # 1. Setup scanner registry with real scanners
        scanner_registry = ScannerRegistry()
        
        # Register volume spike scanner
        volume_spike_scanner = VolumeSpikeScanner()
        scanner_registry.register_scanner(volume_spike_scanner)
        
        # Register support resistance scanner
        support_resistance_scanner = SupportResistanceScanner()
        scanner_registry.register_scanner(support_resistance_scanner)
        
        # 2. Create scan criteria
        symbols = [Symbol(value="RELIANCE-EQ"), Symbol(value="TCS-EQ")]
        criteria = ScanCriteria(
            symbols=symbols,
            scan_date=date.today(),
            volume_spike_threshold=Decimal('2.0'),  # 2x volume spike
            support_resistance_precision=Decimal('0.01'),  # 1% precision
            max_results=50
        )
        
        # 3. Setup mock scanner port responses
        self.mock_registry_port.is_scanner_registered.return_value = True
        self.mock_scanner_port.validate_scan_criteria.return_value = True
        
        # Create mock results
        mock_result1 = Mock(spec=ScanResult)
        mock_result1.symbol = Symbol(value="RELIANCE-EQ")
        mock_result1.signal_strength = Decimal('0.85')
        mock_result1.confidence = Decimal('0.9')
        mock_result1.risk_score = Decimal('0.3')
        mock_result1.get_quality_score.return_value = Decimal('0.82')
        mock_result1.scanner_type = "volume_spike"
        mock_result1.current_price = Price(value=Decimal('2500.00'))
        mock_result1.current_volume = 50000
        mock_result1.average_volume = 25000
        mock_result1.volume_ratio = Decimal('2.0')
        mock_result1.scanner_data = {
            "volume_spike_threshold": 2.0,
            "volume_ratio": 2.0,
            "historical_avg_volume": 25000,
            "volume_percentile": 95.0
        }
        mock_result1.metadata = {
            "scan_date": date.today().isoformat(),
            "data_periods_used": 20
        }
        
        mock_result2 = Mock(spec=ScanResult)
        mock_result2.symbol = Symbol(value="TCS-EQ")
        mock_result2.signal_strength = Decimal('0.75')
        mock_result2.confidence = Decimal('0.85')
        mock_result2.risk_score = Decimal('0.25')
        mock_result2.get_quality_score.return_value = Decimal('0.70')
        mock_result2.scanner_type = "volume_spike"
        mock_result2.current_price = Price(value=Decimal('3500.00'))
        mock_result2.current_volume = 30000
        mock_result2.average_volume = 15000
        mock_result2.volume_ratio = Decimal('2.0')
        mock_result2.scanner_data = {
            "volume_spike_threshold": 2.0,
            "volume_ratio": 2.0,
            "historical_avg_volume": 15000,
            "volume_percentile": 90.0
        }
        mock_result2.metadata = {
            "scan_date": date.today().isoformat(),
            "data_periods_used": 20
        }
        
        self.mock_scanner_port.execute_scan.return_value = [mock_result1, mock_result2]
        
        # 4. Execute single scanner workflow
        results = self.scanner_app_service.execute_single_scan("volume_spike", criteria)
        
        # 5. Verify complete workflow
        assert len(results) == 2
        assert results[0].symbol.value == "RELIANCE-EQ"
        assert results[1].symbol.value == "TCS-EQ"
        
        # Verify result quality
        assert results[0].signal_strength == Decimal('0.85')
        assert results[0].confidence == Decimal('0.9')
        assert results[0].risk_score == Decimal('0.3')
        assert results[0].get_quality_score() == Decimal('0.82')
        
        # Verify scanner-specific data
        assert "volume_spike_threshold" in results[0].scanner_data
        assert "volume_ratio" in results[0].scanner_data
        assert "historical_avg_volume" in results[0].scanner_data
        assert "volume_percentile" in results[0].scanner_data
        
        # Verify metadata
        assert "scan_date" in results[0].metadata
        assert "data_periods_used" in results[0].metadata
        
        # 6. Verify mock interactions
        self.mock_registry_port.is_scanner_registered.assert_called_once_with("volume_spike")
        self.mock_scanner_port.validate_scan_criteria.assert_called_once()
        self.mock_scanner_port.execute_scan.assert_called_once()
        
    def test_complete_multi_scanner_workflow(self):
        """Test complete multi-scanner workflow from start to finish."""
        # 1. Setup scanner registry
        scanner_registry = ScannerRegistry()
        
        # Register scanners
        volume_spike_scanner = VolumeSpikeScanner()
        support_resistance_scanner = SupportResistanceScanner()
        
        scanner_registry.register_scanner(volume_spike_scanner)
        scanner_registry.register_scanner(support_resistance_scanner)
        
        # 2. Create scan criteria
        symbols = [Symbol(value="RELIANCE-EQ"), Symbol(value="TCS-EQ"), Symbol(value="INFY-EQ")]
        criteria = ScanCriteria(
            symbols=symbols,
            scan_date=date.today(),
            volume_spike_threshold=Decimal('2.0'),
            support_resistance_precision=Decimal('0.01'),
            max_results=50
        )
        
        # 3. Setup mock responses
        self.mock_registry_port.is_scanner_registered.return_value = True
        
        # Create mock results for volume spike scanner
        volume_results = []
        for i, symbol in enumerate(symbols[:2]):  # First 2 symbols for volume spike
            mock_result = Mock(spec=ScanResult)
            mock_result.symbol = symbol
            mock_result.signal_strength = Decimal(f'0.{85 - i*5}')  # 0.85, 0.80
            mock_result.confidence = Decimal(f'0.{90 - i*5}')      # 0.90, 0.85
            mock_result.risk_score = Decimal(f'0.{30 + i*5}')      # 0.30, 0.35
            mock_result.get_quality_score.return_value = Decimal(f'0.{82 - i*5}')  # 0.82, 0.77
            mock_result.scanner_type = "volume_spike"
            mock_result.current_price = Price(value=Decimal(f'{2500 + i*1000}.00'))
            mock_result.current_volume = 50000 - i*10000
            mock_result.average_volume = 25000 - i*5000
            mock_result.volume_ratio = Decimal('2.0')
            mock_result.scanner_data = {
                "volume_spike_threshold": 2.0,
                "volume_ratio": 2.0,
                "historical_avg_volume": 25000 - i*5000,
                "volume_percentile": 95.0 - i*5
            }
            mock_result.metadata = {
                "scan_date": date.today().isoformat(),
                "data_periods_used": 20
            }
            volume_results.append(mock_result)
        
        # Create mock results for support resistance scanner
        sr_results = []
        for i, symbol in enumerate(symbols[1:]):  # Last 2 symbols for support resistance
            mock_result = Mock(spec=ScanResult)
            mock_result.symbol = symbol
            mock_result.signal_strength = Decimal(f'0.{75 - i*5}')  # 0.75, 0.70
            mock_result.confidence = Decimal(f'0.{80 - i*5}')       # 0.80, 0.75
            mock_result.risk_score = Decimal(f'0.{25 + i*5}')       # 0.25, 0.30
            mock_result.get_quality_score.return_value = Decimal(f'0.{70 - i*5}')  # 0.70, 0.65
            mock_result.scanner_type = "support_resistance"
            mock_result.current_price = Price(value=Decimal(f'{3500 + i*500}.00'))
            mock_result.target_price = Price(value=Decimal(f'{3600 + i*500}.00'))
            mock_result.stop_loss_price = Price(value=Decimal(f'{3400 + i*500}.00'))
            mock_result.scanner_data = {
                "level_type": "resistance" if i == 0 else "support",
                "level_price": float(3600 + i*500),
                "level_strength": 0.8 - i*0.1,
                "level_touches": 3 + i,
                "distance_percentage": 2.5 - i*0.5
            }
            mock_result.metadata = {
                "scan_date": date.today().isoformat(),
                "data_periods_used": 50
            }
            sr_results.append(mock_result)
        
        # Setup multi-scanner results
        multi_scanner_results = {
            "volume_spike": volume_results,
            "support_resistance": sr_results
        }
        
        self.mock_scanner_port.execute_multi_scanner_scan.return_value = multi_scanner_results
        
        # 4. Execute multi-scanner workflow
        scanner_types = ["volume_spike", "support_resistance"]
        results = self.scanner_app_service.execute_multi_scanner_scan(scanner_types, criteria)
        
        # 5. Verify complete workflow
        assert len(results) == 2
        assert "volume_spike" in results
        assert "support_resistance" in results
        
        # Verify volume spike results
        volume_spike_results = results["volume_spike"]
        assert len(volume_spike_results) == 2
        assert volume_spike_results[0].symbol.value == "RELIANCE-EQ"
        assert volume_spike_results[1].symbol.value == "TCS-EQ"
        
        # Verify support resistance results
        sr_results_returned = results["support_resistance"]
        assert len(sr_results_returned) == 2
        assert sr_results_returned[0].symbol.value == "TCS-EQ"
        assert sr_results_returned[1].symbol.value == "INFY-EQ"
        
        # 6. Get consolidated results
        consolidated = self.scanner_app_service.get_consolidated_results(results, max_results=10)
        
        # Should have 3 unique symbols consolidated
        assert len(consolidated) == 3
        
        # Verify that symbols are deduplicated
        symbol_set = set(result.symbol.value for result in consolidated)
        assert len(symbol_set) == 3
        assert "RELIANCE-EQ" in symbol_set
        assert "TCS-EQ" in symbol_set
        assert "INFY-EQ" in symbol_set
        
        # 7. Verify mock interactions
        assert self.mock_registry_port.is_scanner_registered.call_count == 2
        self.mock_scanner_port.execute_multi_scanner_scan.assert_called_once()
        
    def test_complete_market_overview_workflow(self):
        """Test complete market overview workflow."""
        # 1. Setup scanner registry
        scanner_registry = ScannerRegistry()
        
        # Register scanners
        volume_spike_scanner = VolumeSpikeScanner()
        support_resistance_scanner = SupportResistanceScanner()
        
        scanner_registry.register_scanner(volume_spike_scanner)
        scanner_registry.register_scanner(support_resistance_scanner)
        
        # 2. Setup mock responses for status
        self.mock_registry_port.get_scanner_health_status.return_value = {
            "volume_spike": {"status": "HEALTHY", "error_rate": 0.0},
            "support_resistance": {"status": "HEALTHY", "error_rate": 0.0}
        }
        
        self.mock_registry_port.get_scanner_metadata.return_value = [
            {"name": "volume_spike", "description": "Volume spike scanner", "category": "volume"},
            {"name": "support_resistance", "description": "Support/resistance scanner", "category": "technical"}
        ]
        
        self.mock_scanner_port.get_available_scanners.return_value = ["volume_spike", "support_resistance"]
        
        # 3. Execute market overview workflow
        status = self.scanner_app_service.get_scanner_status()
        
        # 4. Verify complete workflow
        assert "available_scanners" in status
        assert "health_status" in status
        assert "scanner_metadata" in status
        assert "total_scanners" in status
        
        assert status["total_scanners"] == 2
        assert len(status["available_scanners"]) == 2
        assert len(status["health_status"]) == 2
        assert len(status["scanner_metadata"]) == 2
        
        # Verify scanner details
        assert "volume_spike" in status["available_scanners"]
        assert "support_resistance" in status["available_scanners"]
        
        # Verify health status
        assert status["health_status"]["volume_spike"]["status"] == "HEALTHY"
        assert status["health_status"]["support_resistance"]["status"] == "HEALTHY"
        
        # Verify metadata
        scanner_names = [meta["name"] for meta in status["scanner_metadata"]]
        assert "volume_spike" in scanner_names
        assert "support_resistance" in scanner_names
        
        # 5. Verify mock interactions
        self.mock_registry_port.get_scanner_health_status.assert_called_once()
        self.mock_registry_port.get_scanner_metadata.assert_called_once()
        self.mock_scanner_port.get_available_scanners.assert_called_once()
        
    def test_complete_scan_configuration_validation_workflow(self):
        """Test complete scan configuration validation workflow."""
        # 1. Setup scanner registry
        scanner_registry = ScannerRegistry()
        
        # Register volume spike scanner
        volume_spike_scanner = VolumeSpikeScanner()
        scanner_registry.register_scanner(volume_spike_scanner)
        
        # 2. Create valid scan criteria
        symbols = [Symbol(value="RELIANCE-EQ")]
        criteria = ScanCriteria(
            symbols=symbols,
            scan_date=date.today(),
            volume_spike_threshold=Decimal('2.0'),
            max_results=50
        )
        
        # 3. Setup mock responses
        self.mock_registry_port.is_scanner_registered.return_value = True
        self.mock_scanner_port.validate_scan_criteria.return_value = True
        
        # 4. Execute configuration validation workflow
        validation_result = self.scanner_app_service.validate_scan_configuration("volume_spike", criteria)
        
        # 5. Verify complete workflow
        assert "is_valid" in validation_result
        assert "scanner_available" in validation_result
        assert "criteria_valid" in validation_result
        assert "data_available" in validation_result
        assert "issues" in validation_result
        
        # Should be completely valid
        assert validation_result["is_valid"] == True
        assert validation_result["scanner_available"] == True
        assert validation_result["criteria_valid"] == True
        assert validation_result["data_available"] == True
        assert len(validation_result["issues"]) == 0
        
        # 6. Verify mock interactions
        self.mock_registry_port.is_scanner_registered.assert_called_once_with("volume_spike")
        self.mock_scanner_port.validate_scan_criteria.assert_called_once()
        
    def test_complete_scanner_failure_handling_workflow(self):
        """Test complete scanner failure handling workflow."""
        # 1. Setup scanner registry
        scanner_registry = ScannerRegistry()
        
        # Register volume spike scanner
        volume_spike_scanner = VolumeSpikeScanner()
        scanner_registry.register_scanner(volume_spike_scanner)
        
        # 2. Create scan criteria
        symbols = [Symbol(value="RELIANCE-EQ")]
        criteria = ScanCriteria(
            symbols=symbols,
            scan_date=date.today(),
            volume_spike_threshold=Decimal('2.0'),
            max_results=50
        )
        
        # 3. Setup mock responses for failure case
        self.mock_registry_port.is_scanner_registered.return_value = True
        self.mock_scanner_port.validate_scan_criteria.return_value = False  # Invalid criteria
        
        # 4. Execute scanner with invalid configuration
        validation_result = self.scanner_app_service.validate_scan_configuration("volume_spike", criteria)
        
        # 5. Verify failure handling
        assert validation_result["is_valid"] == False
        assert validation_result["scanner_available"] == True
        assert validation_result["criteria_valid"] == False  # Failed validation
        assert validation_result["data_available"] == True
        assert len(validation_result["issues"]) > 0
        
        # Should have specific validation issues
        issues = validation_result["issues"]
        assert any("invalid" in issue.lower() for issue in issues)
        
        # 6. Verify mock interactions
        self.mock_registry_port.is_scanner_registered.assert_called_once_with("volume_spike")
        self.mock_scanner_port.validate_scan_criteria.assert_called_once()

if __name__ == '__main__':
    pytest.main([__file__, '-v'])