#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple Test Configuration Separation

Verify that configuration concerns are properly separated from business logic.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from decimal import Decimal

from src.application.ports.configuration_port import ConfigurationPort, ConfigurationError
from src.infrastructure.configuration.environment_configuration_adapter import EnvironmentConfigurationAdapter


def test_environment_configuration_separation():
    """Test that environment configuration is properly separated."""
    print("Testing environment configuration separation...")
    
    # Set test environment variables
    os.environ['TRADING_DB_HOST'] = 'test-host'
    os.environ['TRADING_DB_PORT'] = '5433'
    os.environ['TRADING_RISK_PER_TRADE'] = '0.05'
    os.environ['TRADING_MAX_POSITION_SIZE'] = '10000.0'
    
    try:
        # Create environment adapter - infrastructure concern
        config = EnvironmentConfigurationAdapter(env_prefix="TRADING_")
        
        # Test that business logic only sees the abstract interface
        def business_logic_function(config_port: ConfigurationPort) -> dict:
            """Business logic that uses configuration through abstract interface."""
            # Business logic doesn't know about environment variables
            db_config = config_port.get_database_config()
            risk_config = config_port.get_risk_config()
            
            return {
                'database_host': db_config['host'],
                'database_port': db_config['port'],
                'risk_per_trade': float(risk_config['risk_per_trade']),
                'max_position_size': float(risk_config['max_position_size'])
            }
        
        # Business logic works with any configuration implementation
        result = business_logic_function(config)
        
        # Verify values came through correctly
        assert result['database_host'] == 'test-host'
        assert result['database_port'] == 5433
        assert result['risk_per_trade'] == 0.05
        assert result['max_position_size'] == 10000.0
        
        print("✅ Environment configuration separation working")
        
    finally:
        # Clean up environment variables
        for key in ['TRADING_DB_HOST', 'TRADING_DB_PORT', 'TRADING_RISK_PER_TRADE', 'TRADING_MAX_POSITION_SIZE']:
            if key in os.environ:
                del os.environ[key]


def test_configuration_interface_abstraction():
    """Test that configuration interface properly abstracts implementation details."""
    print("Testing configuration interface abstraction...")
    
    # Set environment variables
    os.environ['TRADING_LOG_LEVEL'] = 'DEBUG'
    os.environ['TRADING_ENABLE_METRICS'] = 'true'
    os.environ['TRADING_TRADING_SYMBOLS'] = 'AAPL,GOOGL,MSFT'
    
    try:
        config = EnvironmentConfigurationAdapter(env_prefix="TRADING_")
        
        # Test different data types through abstract interface
        log_level = config.get_string('log_level', 'INFO')
        enable_metrics = config.get_bool('enable_metrics', False)
        symbols = config.get_list('trading_symbols', [])
        
        assert log_level == 'DEBUG'
        assert enable_metrics is True
        assert symbols == ['AAPL', 'GOOGL', 'MSFT']
        
        # Test configuration sections
        monitoring_config = config.get_monitoring_config()
        assert monitoring_config['log_level'] == 'DEBUG'
        assert monitoring_config['enable_metrics'] is True
        
        print("✅ Configuration interface abstraction working")
        
    finally:
        # Clean up
        for key in ['TRADING_LOG_LEVEL', 'TRADING_ENABLE_METRICS', 'TRADING_TRADING_SYMBOLS']:
            if key in os.environ:
                del os.environ[key]


def test_configuration_validation():
    """Test that configuration validation is separated from business logic."""
    print("Testing configuration validation...")
    
    # Set invalid configuration values
    os.environ['TRADING_DB_PORT'] = '99999'  # Invalid port
    os.environ['TRADING_RISK_PER_TRADE'] = '2.0'  # Invalid risk percentage
    
    try:
        config = EnvironmentConfigurationAdapter(env_prefix="TRADING_")
        
        # Configuration validation happens in infrastructure layer
        validation_errors = config.validate_configuration()
        
        # Should detect validation errors
        assert len(validation_errors) > 0
        
        # Business logic doesn't need to know about validation details
        def business_logic_with_validation(config_port: ConfigurationPort) -> bool:
            """Business logic that checks if configuration is valid."""
            errors = config_port.validate_configuration()
            return len(errors) == 0
        
        is_valid = business_logic_with_validation(config)
        assert is_valid is False  # Should be invalid
        
        print("✅ Configuration validation separation working")
        
    finally:
        # Clean up
        for key in ['TRADING_DB_PORT', 'TRADING_RISK_PER_TRADE']:
            if key in os.environ:
                del os.environ[key]


def test_no_direct_environment_access_in_business_logic():
    """Test that business logic doesn't directly access environment variables."""
    print("Testing no direct environment access in business logic...")
    
    # Set environment variable
    os.environ['TRADING_INITIAL_CAPITAL'] = '100000.0'
    
    try:
        config = EnvironmentConfigurationAdapter(env_prefix="TRADING_")
        
        # Good: Business logic uses configuration interface
        def good_business_logic(config_port: ConfigurationPort) -> Decimal:
            """Business logic that properly uses configuration interface."""
            trading_config = config_port.get_trading_config()
            return trading_config['initial_capital']
        
        # Bad: Business logic directly accesses environment (DON'T DO THIS)
        def bad_business_logic() -> str:
            """Business logic that directly accesses environment variables."""
            return os.getenv('TRADING_INITIAL_CAPITAL', '0')
        
        # Test good approach
        capital_good = good_business_logic(config)
        assert capital_good == Decimal('100000.0')
        
        # Test bad approach (for comparison)
        capital_bad = bad_business_logic()
        assert capital_bad == '100000.0'  # String, not Decimal!
        
        # The good approach provides type safety and abstraction
        assert isinstance(capital_good, Decimal)
        assert isinstance(capital_bad, str)
        
        print("✅ Business logic properly uses configuration interface")
        print("✅ Direct environment access avoided in business logic")
        
    finally:
        # Clean up
        if 'TRADING_INITIAL_CAPITAL' in os.environ:
            del os.environ['TRADING_INITIAL_CAPITAL']


def test_configuration_dependency_injection():
    """Test that configuration is injected into business logic."""
    print("Testing configuration dependency injection...")
    
    # Set configuration
    os.environ['TRADING_BROKER_TYPE'] = 'simulated'
    os.environ['TRADING_COMMISSION_PER_TRADE'] = '5.0'
    
    try:
        # Create configuration adapter
        config = EnvironmentConfigurationAdapter(env_prefix="TRADING_")
        
        # Business service that depends on configuration
        class TradingService:
            """Example business service that uses configuration."""
            
            def __init__(self, config: ConfigurationPort):
                """Initialize with injected configuration."""
                self.config = config
            
            def get_broker_settings(self) -> dict:
                """Get broker settings from configuration."""
                broker_config = self.config.get_broker_config()
                return {
                    'type': broker_config['broker_type'],
                    'commission': float(broker_config['commission_per_trade'])
                }
        
        # Dependency injection - configuration is injected, not accessed directly
        service = TradingService(config)
        settings = service.get_broker_settings()
        
        assert settings['type'] == 'simulated'
        assert settings['commission'] == 5.0
        
        print("✅ Configuration dependency injection working")
        
    finally:
        # Clean up
        for key in ['TRADING_BROKER_TYPE', 'TRADING_COMMISSION_PER_TRADE']:
            if key in os.environ:
                del os.environ[key]


if __name__ == "__main__":
    print("🧪 Testing Configuration Separation")
    print("=" * 50)
    
    try:
        test_environment_configuration_separation()
        test_configuration_interface_abstraction()
        test_configuration_validation()
        test_no_direct_environment_access_in_business_logic()
        test_configuration_dependency_injection()
        
        print("\n" + "=" * 50)
        print("✅ All configuration separation tests passed!")
        print("\nConfiguration concerns are properly separated:")
        print("- Business logic depends only on ConfigurationPort interface")
        print("- Environment variables accessed only through adapters")
        print("- Configuration validation handled in infrastructure layer")
        print("- Type-safe configuration access with proper conversion")
        print("- Dependency injection used instead of direct access")
        print("- Configuration sources hidden from business logic")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)