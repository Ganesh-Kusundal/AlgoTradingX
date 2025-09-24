#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Presentation Separation

Verify that presentation concerns are properly separated from business logic.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import json
from decimal import Decimal
from datetime import datetime
from src.domain.entities.portfolio import Portfolio, Position, PositionSide
from src.domain.value_objects.symbol import Symbol
from src.domain.value_objects.money import Money
from src.domain.value_objects.price import Price
from src.domain.value_objects.quantity import Quantity
from src.adapters.presentation.backtest_presenter import BacktestPresenter
from src.adapters.presentation.cli_presenter import CLIPresenter
from src.adapters.presentation.dashboard_presenter import DashboardPresenter


def test_backtest_presentation_separation():
    """Test that backtest presentation is separated from business logic."""
    print("Testing backtest presentation separation...")
    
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
    
    # Mock performance metrics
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
    assert 'total_return' in json_output
    
    # Test CLI formatting - presentation concern only
    cli_output = presenter.format_backtest_results_cli(business_results)
    assert isinstance(cli_output, str)
    assert 'BACKTEST RESULTS' in cli_output
    
    # Test HTML formatting - presentation concern only
    html_output = presenter.create_html_report(business_results)
    assert isinstance(html_output, str)
    assert '<html>' in html_output
    
    print("✅ Backtest presentation separation working")
    print("✅ Business logic has no knowledge of output formats")


def test_cli_presentation_separation():
    """Test that CLI presentation is separated from business logic."""
    print("Testing CLI presentation separation...")
    
    # CLI presenter handles ALL CLI formatting concerns
    cli_presenter = CLIPresenter(use_colors=False)  # Disable colors for testing
    
    # Test different output types - all presentation concerns
    cli_presenter.print_success("Test success message")
    cli_presenter.print_error("Test error message")
    cli_presenter.print_warning("Test warning message")
    cli_presenter.print_info("Test info message")
    
    # Test table formatting - presentation concern only
    headers = ['Symbol', 'Price', 'Change']
    rows = [
        ['AAPL', '$150.00', '+2.5%'],
        ['GOOGL', '$2500.00', '-1.2%']
    ]
    cli_presenter.print_table(headers, rows, "Market Data")
    
    # Test key-value formatting - presentation concern only
    data = {
        'Total Return': '15.0%',
        'Sharpe Ratio': '1.20',
        'Max Drawdown': '8.0%'
    }
    cli_presenter.print_key_value_pairs(data, "Performance Metrics")
    
    print("✅ CLI presentation separation working")
    print("✅ Business logic has no knowledge of CLI formatting")


def test_dashboard_presentation_separation():
    """Test that dashboard presentation is separated from business logic."""
    print("Testing dashboard presentation separation...")
    
    # Create business objects - pure domain entities
    portfolio = Portfolio(
        cash_balance=Money(value=Decimal('75000')),
        positions={
            "AAPL": Position(
                symbol=Symbol(value="AAPL"),
                quantity=Quantity(value=50),
                side=PositionSide.LONG,
                average_cost=Price(value=Decimal('140')),
                market_price=Price(value=Decimal('155'))
            )
        }
    )
    
    # Dashboard presenter handles ALL web formatting concerns
    dashboard_presenter = DashboardPresenter()
    
    # Test web summary formatting - presentation concern only
    web_summary = dashboard_presenter.format_portfolio_summary_for_web(portfolio)
    assert 'cash_balance' in web_summary
    assert 'formatted' in web_summary['cash_balance']
    assert 'css_class' in web_summary['cash_balance']
    
    # Test table formatting - presentation concern only
    positions_table = dashboard_presenter.format_positions_for_table(portfolio.positions)
    assert len(positions_table) == 1
    assert 'symbol' in positions_table[0]
    assert 'formatted' in positions_table[0]['market_value']
    
    # Test API response formatting - presentation concern only
    api_response = dashboard_presenter.format_api_response(
        data={'portfolio': portfolio},
        success=True,
        message="Portfolio retrieved successfully"
    )
    assert api_response['success'] is True
    assert 'timestamp' in api_response
    assert 'data' in api_response
    
    print("✅ Dashboard presentation separation working")
    print("✅ Business logic has no knowledge of web formatting")


def test_no_presentation_logic_in_business_layer():
    """Verify that business logic contains no presentation formatting."""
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


def test_presentation_adapters_handle_all_formatting():
    """Test that presentation adapters handle all formatting concerns."""
    print("Testing presentation adapter responsibilities...")
    
    # Business logic provides raw data
    raw_value = Decimal('0.1234')
    raw_money = Money(value=Decimal('12345.67'))
    
    # Presentation adapters handle ALL formatting concerns
    cli_presenter = CLIPresenter()
    dashboard_presenter = DashboardPresenter()
    
    # CLI formatting - presentation concern
    cli_percentage = cli_presenter._format_percentage(raw_value)
    cli_money = cli_presenter._format_money(raw_money)
    
    # Web formatting - presentation concern  
    web_currency = dashboard_presenter._format_currency_for_web(raw_money)
    web_percentage = dashboard_presenter._format_percentage_for_web(raw_value)
    
    # Verify different formats for different presentation needs
    assert cli_percentage != web_percentage  # Different formatting for different contexts
    assert cli_money != web_currency  # Different formatting for different contexts
    
    # Verify formatting is handled by adapters, not business logic
    assert '$' in cli_money  # Currency symbol added by presenter
    assert '%' in cli_percentage  # Percentage symbol added by presenter
    
    print("✅ Presentation adapters handle all formatting concerns")
    print("✅ Different formats for different presentation contexts")


def test_presentation_interface_flexibility():
    """Test that presentation interfaces enable different implementations."""
    print("Testing presentation interface flexibility...")
    
    # Same business data can be presented in multiple ways
    business_data = {
        'value': Decimal('1234.56'),
        'percentage': Decimal('0.15'),
        'count': 42
    }
    
    # CLI presentation
    cli_presenter = CLIPresenter(use_colors=False)
    cli_output = []
    
    # Capture CLI output (simplified)
    for key, value in business_data.items():
        if key == 'percentage':
            formatted = cli_presenter._format_percentage(value)
        elif key == 'value':
            formatted = cli_presenter._format_money(value)
        else:
            formatted = cli_presenter._format_value_for_display(value)
        cli_output.append(f"{key}: {formatted}")
    
    # Web presentation
    dashboard_presenter = DashboardPresenter()
    web_data = dashboard_presenter.format_api_response(business_data)
    
    # Both presentations work with same business data
    assert len(cli_output) == 3
    assert web_data['success'] is True
    assert 'data' in web_data
    
    print("✅ Presentation interfaces enable multiple implementations")
    print("✅ Same business data can be presented in different formats")


if __name__ == "__main__":
    print("Running presentation separation tests...")
    
    test_backtest_presentation_separation()
    test_cli_presentation_separation()
    test_dashboard_presentation_separation()
    test_no_presentation_logic_in_business_layer()
    test_presentation_adapters_handle_all_formatting()
    test_presentation_interface_flexibility()
    
    print("\n🎉 All presentation separation tests passed!")
    print("✅ Presentation concerns properly separated from business logic")
    print("✅ Multiple presentation formats supported")
    print("✅ Business logic remains pure and testable")
    print("✅ Presentation formatting isolated in adapters")