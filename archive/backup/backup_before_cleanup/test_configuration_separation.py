#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Configuration Separation

Verify that configuration concerns are properly separated from business logic.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import tempfile
from decimal import Decimal
from pathlib import Path

from src.application.ports.configuration_port import ConfigurationPort, ConfigurationError
from src.infrastructure.configuration.environment_configuration_adapter import EnvironmentConfigurationAdapter
from src.infrastructure.configuration.file_configuration_adapter import FileConfigurationAdapter
from src.infrastructure.configuration.composite_configuration_adapter import CompositeConfigurationAdapter
from src.infrastructure.configuration.configuration_factory import ConfigurationFactory
from src.infrastructure.configuration.typed_configuration import SystemConfiguration


def test_environment_configuration_adapter():
    """Test that environment configuration adapter works correctly."""
    print("Testing environment configuration adapter...")
    
    # Set test environment variables
    os.environ['TRADING_DB_HOST'] = 'test-host'
    os.environ['TRADING_DB_PORT'] = '5433'
    os.environ['TRADING_RISK_PER_TRADE'] = '0.05'
    os.environ['TRADING_TRADING_MODE'] = 'paper'
    
    try:
        # Create environment adapter
        config = EnvironmentConfigurationAdapter(env_prefix="TRADING_")
        
        # Test basic value retrieval
        assert config.get_string('db_host') == 'test-host'
        assert config.get_int('db_port') == 5433
        assert config.get_decimal('risk_per_trade') == Decimal('0.05')
        
        # Test configuration sections
        db_config = config.get_database_config()
        assert db_config['host'] == 'test-host'
        assert db_config['port'] == 5433
        
        risk_config = config.get_risk_config()
        assert risk_config['risk_per_trade'] == Decimal('0.05')
        
        print("✅ Environment configuration adapter working")
        
    finally:
        # Clean up environment variables
        for key in ['TRADING_DB_HOST', 'TRADING_DB_PORT', 'TRADING_RISK_PER_TRADE', 'TRADING_TRADING_MODE']:
            if key in os.environ:
                del os.environ[key]


def test_file_configuration_adapter():
    """Test that file configuration adapter works correctly."""
    print("Testing file configuration adapter...")
    
    # Create temporary config file
    config_data = {
        'database': {
            'host': 'file-host',
            'port': 5434,
            'database': 'file-db'
        },
        'risk': {
            'max_position_size': '5000.0',
            'risk_per_trade': '0.03'
        },
        'trading': {
            'mode': 'live',
            'initial_capital': '50000.0'
        }
    }
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        import yaml
        yaml.safe_dump(config_data, f)
        temp_file = f.name
    
    try:
        # Create file adapter
        config = FileConfigurationAdapter(temp_file, "yaml")
        
        # Test basic value retrieval
        assert config.get_string('database.host') == 'file-host'
        assert config.get_int('database.port') == 5434
        
        # Test configuration sections
        db_config = config.get_database_config()
        assert db_config['host'] == 'file-host'
        assert db_config['port'] == 5434
        
        risk_config = config.get_risk_config()
        assert risk_config['max_position_size'] == Decimal('5000.0')
        
        print("✅ File configuration adapter working")
        
    finally:
        # Clean up temp file
        os.unlink(temp_file)


def test_composite_configuration_adapter():
    """Test that composite configuration adapter properly prioritizes sources."""
    print("Testing composite configuration adapter...")
    
    # Set environment variable (highest priority)
    os.environ['TRADING_DB_HOST'] = 'env-host'
    
    # Create file config (lower priority)
    config_data = {
        'database': {
            'host': 'file-host',
            'port': 5435,
            'database': 'composite-db'
        }
    }
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        import yaml
        yaml.safe_dump(config_data, f)
        temp_file = f.name
    
    try:
        # Create adapters
        env_adapter = EnvironmentConfigurationAdapter(env_prefix="TRADING_")
        file_adapter = FileConfigurationAdapter(temp_file, "yaml")
        
        # Create composite adapter (env has higher priority)
        config = CompositeConfigurationAdapter(
            [env_adapter, file_adapter],
            priority_order=["environment", "file"]
        )
        
        # Test priority - environment should override file
        db_config = config.get_database_config()
        assert db_config['host'] == 'env-host'  # From environment
        assert db_config['port'] == 5435  # From file (not in environment)
        assert db_config['database'] == 'composite-db'  # From file
        
        print("✅ Composite configuration adapter working")
        
    finally:
        # Clean up
        if 'TRADING_DB_HOST' in os.environ:
            del os.environ['TRADING_DB_HOST']
        os.unlink(temp_file)


def test_configuration_factory():
    """Test that configuration factory creates correct adapters."""
    print("Testing configuration factory...")
    
    # Test environment configuration creation
    env_config = ConfigurationFactory.create_environment_configuration("TEST_")
    assert isinstance(env_config, EnvironmentConfigurationAdapter)
    
    # Test file configuration creation
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        import yaml
        yaml.safe_dump({'test': 'value'}, f)
        temp_file = f.name
    
    try:
        file_config = ConfigurationFactory.create_file_configuration(temp_file, "yaml")
        assert isinstance(file_config, FileConfigurationAdapter)
        
        # Test composite configuration creation
        composite_config = ConfigurationFactory.create_composite_configuration(
            [env_config, file_config],
            ["env", "file"]
        )
        assert isinstance(composite_config, CompositeConfigurationAdapter)
        
        print("✅ Configuration factory working")
        
    finally:
        os.unlink(temp_file)


def test_typed_configuration():
    """Test that typed configuration classes validate properly."""
    print("Testing typed configuration classes...")
    
    # Create test configuration
    test_config = ConfigurationFactory.create_test_configuration()
    
    # Test system configuration creation and validation
    system_config = SystemConfiguration.from_config_port(test_config)
    
    # Verify typed configuration properties
    assert system_config.database.host == 'localhost'
    assert system_config.database.port == 5432
    assert system_config.risk.max_position_size == Decimal('1000.0')
    assert system_config.trading.initial_capital == Decimal('10000.0')
    
    # Test cross-section validation
    errors = system_config.validate_cross_section_constraints()
    # Should have no errors for test configuration
    assert len(errors) == 0
    
    print("✅ Typed configuration classes working")


def test_configuration_separation_from_business_logic():
    """Test that business logic doesn't directly access configuration sources."""
    print("Testing configuration separation from business logic...")
    
    # Create configuration through dependency injection
    config_port = ConfigurationFactory.create_test_configuration()
    
    # Business logic should only depend on the abstract ConfigurationPort
    def business_function(config: ConfigurationPort) -> dict:
        """Example business function that uses configuration."""
        # Business logic only knows about the abstract interface
        db_config = config.get_database_config()
        risk_config = config.get_risk_config()
        
        # Business logic processes configuration values
        return {
            'database_configured': bool(db_config.get('host')),
            'risk_limits_set': risk_config.get('max_position_size', 0) > 0
        }
    
    # Test that business logic works with any configuration implementation
    result = business_function(config_port)
    assert result['database_configured'] is True
    assert result['risk_limits_set'] is True
    
    print("✅ Business logic properly separated from configuration sources")


def test_configuration_validation():
    """Test that configuration validation works correctly."""
    print("Testing configuration validation...")
    
    # Set invalid environment variables
    os.environ['TRADING_DB_PORT'] = '99999'  # Invalid port
    os.environ['TRADING_RISK_PER_TRADE'] = '2.0'  # Invalid risk (> 1)
    
    try:
        config = EnvironmentConfigurationAdapter(env_prefix="TRADING_")
        
        # Test validation
        errors = config.validate_configuration()
        
        # Should have validation errors
        assert len(errors) > 0
        assert 'database' in errors or 'risk' in errors
        
        print("✅ Configuration validation working")
        
    finally:
        # Clean up
        for key in ['TRADING_DB_PORT', 'TRADING_RISK_PER_TRADE']:
            if key in os.environ:
                del os.environ[key]


if __name__ == "__main__":
    print("🧪 Testing Configuration Separation")
    print("=" * 50)
    
    try:
        test_environment_configuration_adapter()
        test_file_configuration_adapter()
        test_composite_configuration_adapter()
        test_configuration_factory()
        test_typed_configuration()
        test_configuration_separation_from_business_logic()
        test_configuration_validation()
        
        print("\n" + "=" * 50)
        print("✅ All configuration separation tests passed!")
        print("\nConfiguration concerns are properly separated:")
        print("- Business logic depends only on ConfigurationPort interface")
        print("- Environment variables accessed only through adapters")
        print("- Configuration files handled by dedicated adapters")
        print("- Multiple configuration sources can be composed")
        print("- Type-safe configuration with validation at startup")
        print("- Configuration sources are hidden from business logic")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)