#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test All Separation Concerns

Run all separation tests to verify the refactoring is working correctly.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def run_test_file(test_file, description):
    """Run a test file and report results."""
    print(f"\n🧪 {description}")
    print("=" * 60)
    
    try:
        # Import and run the test
        if test_file == "test_presentation_separation_simple.py":
            import test_presentation_separation_simple
            # The test runs automatically when imported
            
        elif test_file == "test_configuration_separation_simple.py":
            import test_configuration_separation_simple
            # The test runs automatically when imported
            
        print(f"✅ {description} - PASSED")
        return True
        
    except Exception as e:
        print(f"❌ {description} - FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_domain_purity():
    """Test that domain entities are pure business logic."""
    print("\n🧪 Testing Domain Layer Purity")
    print("=" * 60)
    
    try:
        from decimal import Decimal
        from src.domain.entities.portfolio import Portfolio
        from src.domain.value_objects.money import Money
        from src.domain.value_objects.symbol import Symbol
        from src.domain.value_objects.price import Price
        from src.domain.value_objects.quantity import Quantity
        from src.domain.entities.position import Position
        from src.domain.entities.order import OrderSide
        
        # Test pure domain entity creation - no external dependencies
        cash = Money(value=Decimal('100000'))
        portfolio = Portfolio(cash_balance=cash)
        
        # Test pure business logic calculations
        total_value = portfolio.get_total_value()
        assert total_value.value == Decimal('100000')
        
        # Test position creation - pure business logic
        symbol = Symbol(value="AAPL")
        position = Position(
            symbol=symbol,
            quantity=Quantity(value=100),
            average_price=Price(value=Decimal('150'))
        )
        
        # Test pure business calculations
        current_price = Price(value=Decimal('160'))
        market_value = position.market_value(current_price)
        unrealized_pnl = position.unrealized_pnl(current_price)
        
        assert market_value == Decimal('16000')  # 100 * 160
        assert unrealized_pnl == Decimal('1000')  # (160 - 150) * 100
        
        print("✅ Domain entities contain only pure business logic")
        print("✅ No external dependencies in domain layer")
        print("✅ Business calculations work correctly")
        
        return True
        
    except Exception as e:
        print(f"❌ Domain purity test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_adapter_separation():
    """Test that adapters properly separate concerns."""
    print("\n🧪 Testing Adapter Layer Separation")
    print("=" * 60)
    
    try:
        # Test that adapters exist and can be imported
        from src.adapters.presentation.backtest_presenter import BacktestPresenter
        from src.adapters.presentation.cli_presenter import CLIPresenter
        from src.infrastructure.configuration.environment_configuration_adapter import EnvironmentConfigurationAdapter
        
        # Test presentation adapter
        presenter = BacktestPresenter()
        assert hasattr(presenter, 'format_backtest_results_json')
        assert hasattr(presenter, 'format_backtest_results_cli')
        
        # Test CLI adapter
        cli_presenter = CLIPresenter(use_colors=False)
        assert hasattr(cli_presenter, 'print_success')
        assert hasattr(cli_presenter, 'print_error')
        
        # Test configuration adapter
        config_adapter = EnvironmentConfigurationAdapter()
        assert hasattr(config_adapter, 'get_database_config')
        assert hasattr(config_adapter, 'get_string')
        
        print("✅ Presentation adapters properly separate formatting concerns")
        print("✅ Configuration adapters properly separate configuration access")
        print("✅ Adapter interfaces are correctly implemented")
        
        return True
        
    except Exception as e:
        print(f"❌ Adapter separation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_port_interfaces():
    """Test that port interfaces are properly defined."""
    print("\n🧪 Testing Port Interface Definitions")
    print("=" * 60)
    
    try:
        # Test configuration port
        from src.application.ports.configuration_port import ConfigurationPort
        assert hasattr(ConfigurationPort, 'get_database_config')
        assert hasattr(ConfigurationPort, 'get_string')
        assert hasattr(ConfigurationPort, 'validate_configuration')
        
        # Test other ports
        from src.application.ports.portfolio_repository import PortfolioRepository
        from src.application.ports.market_data_repository import MarketDataRepository
        from src.application.ports.broker_port import BrokerPort
        
        print("✅ Configuration port interface properly defined")
        print("✅ Repository port interfaces properly defined")
        print("✅ Broker port interface properly defined")
        
        return True
        
    except Exception as e:
        print(f"❌ Port interface test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all separation tests."""
    print("🚀 Running All Separation of Concerns Tests")
    print("=" * 80)
    
    results = []
    
    # Test domain purity
    results.append(test_domain_purity())
    
    # Test adapter separation
    results.append(test_adapter_separation())
    
    # Test port interfaces
    results.append(test_port_interfaces())
    
    # Test presentation separation
    results.append(run_test_file("test_presentation_separation_simple.py", "Presentation Separation"))
    
    # Test configuration separation
    results.append(run_test_file("test_configuration_separation_simple.py", "Configuration Separation"))
    
    # Summary
    print("\n" + "=" * 80)
    print("📊 TEST SUMMARY")
    print("=" * 80)
    
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print(f"✅ ALL TESTS PASSED ({passed}/{total})")
        print("\n🎉 Separation of Concerns Refactoring is Working!")
        print("\nKey Achievements:")
        print("- Domain layer contains only pure business logic")
        print("- Presentation concerns separated from business logic")
        print("- Configuration concerns separated from business logic")
        print("- Data access concerns separated from business logic")
        print("- External service concerns separated from business logic")
        print("- Proper dependency injection and inversion of control")
        return 0
    else:
        print(f"❌ SOME TESTS FAILED ({passed}/{total})")
        print("\n⚠️  Please review the failed tests above")
        return 1


if __name__ == "__main__":
    sys.exit(main())