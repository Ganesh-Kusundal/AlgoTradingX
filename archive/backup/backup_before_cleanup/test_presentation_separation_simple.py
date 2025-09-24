#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple Test for Presentation Separation

Verify that presentation concerns are properly separated from business logic.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from decimal import Decimal
from datetime import datetime
from src.domain.entities.portfolio import Portfolio, Position, PositionSide
from src.domain.value_objects.symbol import Symbol
from src.domain.value_objects.money import Money
from src.domain.value_objects.price import Price
from src.domain.value_objects.quantity import Quantity
from src.adapters.presentation.backtest_presenter import BacktestPresenter


def test_presentation_separation():
    """Test that presentation concerns are separated from business logic."""
    print("Testing presentation separation...")
    
    # Create business objects - pure domain entities
    portfolio = Portfolio(
        cash_balance=Money(value=Decimal('85000')),
        positions={
            "AAPL": Position(
                symbol=Symbol(value="AAPL"),
                quantity=Quantity(value=100),
                side=PositionSide.LONG,
                average_cost=Price(value=Decimal('150')),
                market_price=Price(value=Decimal('160'))
            )
        }
    )
    
    # Mock performance metrics - business data
    performance_metrics = type('MockMetrics', (), {
        'total_return': Decimal('0.15'),
        'annualized_return': Decimal('0.12'),
        'sharpe_ratio': Decimal('1.2'),
        'max_drawdown': Decimal('0.08'),
        'win_rate': Decimal('0.65'),
        'total_trades': 45
    })()
    
    # Business results - no presentation formatting
    business_results = {
        'performance_metrics': performance_metrics,
        'final_portfolio': portfolio
    }
    
    # Presentation adapter handles ALL formatting concerns
    presenter = BacktestPresenter()
    
    # Test JSON formatting - presentation concern only
    json_output = presenter.format_backtest_results_json(business_results)
    assert isinstance(json_output, str)
    assert 'performance_metrics' in json_output
    print("✅ JSON formatting works")
    
    # Test CLI formatting - presentation concern only
    cli_output = presenter.format_backtest_results_cli(business_results)
    assert isinstance(cli_output, str)
    assert 'BACKTEST RESULTS' in cli_output
    print("✅ CLI formatting works")
    
    # Test HTML formatting - presentation concern only
    html_output = presenter.create_html_report(business_results)
    assert isinstance(html_output, str)
    assert '<html>' in html_output
    print("✅ HTML formatting works")
    
    # Test summary formatting - presentation concern only
    summary = presenter.format_backtest_summary(business_results)
    assert isinstance(summary, dict)
    assert 'Total Return' in summary
    print("✅ Summary formatting works")
    
    print("✅ All presentation formatting separated from business logic")


def test_business_logic_purity():
    """Test that business logic contains no presentation concerns."""
    print("Testing business logic purity...")
    
    # Create portfolio using only domain objects - no presentation concerns
    portfolio = Portfolio(
        cash_balance=Money(value=Decimal('50000')),
        positions={
            "AAPL": Position(
                symbol=Symbol(value="AAPL"),
                quantity=Quantity(value=100),
                side=PositionSide.LONG,
                average_cost=Price(value=Decimal('150')),
                market_price=Price(value=Decimal('160'))
            )
        }
    )
    
    # All business operations return domain objects - no formatting
    total_value = portfolio.get_total_value()
    symbols = portfolio.get_symbols()
    is_profitable = portfolio.is_profitable()
    position = portfolio.get_position(Symbol(value="AAPL"))
    pnl = position.unrealized_pnl()
    
    # Verify business logic returns raw domain objects, not formatted strings
    assert isinstance(total_value.value, Decimal)  # Not formatted string
    assert isinstance(symbols, set)  # Not formatted list
    assert isinstance(is_profitable, bool)  # Not formatted text
    assert isinstance(pnl.value, Decimal)  # Not formatted currency
    
    print("✅ Business logic contains no presentation formatting")
    print("✅ Domain entities return raw values, not formatted strings")


def test_presentation_formatting():
    """Test that presentation adapters handle formatting correctly."""
    print("Testing presentation formatting...")
    
    presenter = BacktestPresenter()
    
    # Test percentage formatting
    percentage = presenter._format_percentage(Decimal('0.15'))
    assert percentage == "15.0000%"
    print("✅ Percentage formatting works")
    
    # Test decimal formatting
    decimal_val = presenter._format_decimal(Decimal('1.234567'))
    assert decimal_val == "1.2346"
    print("✅ Decimal formatting works")
    
    # Test money formatting
    money = Money(value=Decimal('12345.67'))
    money_str = presenter._format_money(money)
    assert "$" in money_str
    assert "12,345" in money_str
    print("✅ Money formatting works")
    
    print("✅ All presentation formatting works correctly")


if __name__ == "__main__":
    print("🧪 Testing Presentation Separation")
    print("=" * 50)
    
    try:
        test_presentation_separation()
        test_business_logic_purity()
        test_presentation_formatting()
        
        print("\n" + "=" * 50)
        print("✅ All presentation separation tests passed!")
        print("\nPresentation concerns are properly separated:")
        print("- Presentation adapters handle ALL formatting")
        print("- Business logic contains NO presentation code")
        print("- Multiple output formats supported (JSON, CLI, HTML)")
        print("- Domain entities return raw values only")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)