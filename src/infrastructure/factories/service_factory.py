#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Service Factory Implementation

Application service wiring
"""

from src.application.services.orchestration.trading_orchestrator import TradingOrchestrator
from src.application.services.orchestration.backtest_orchestrator import BacktestOrchestrator
from src.application.services.orchestration.portfolio_orchestrator import PortfolioOrchestrator
from src.application.services.integration.market_data_coordinator import MarketDataCoordinator
from src.application.services.integration.broker_coordinator import BrokerCoordinator
from src.application.services.integration.risk_coordinator import RiskCoordinator

class ServiceFactory:
    def __init__(self, container):
        self.container = container
        
    def create_trading_orchestrator(self):
        """
        Create trading orchestrator with dependencies
        """
        risk_guard = self.container.get("risk_guard")
        orders_port = self.container.get("orders_port")
        return TradingOrchestrator(risk_guard, orders_port)
        
    def create_backtest_orchestrator(self):
        """
        Create backtest orchestrator with dependencies
        """
        backtest_runner = self.container.get("backtest_runner")
        return BacktestOrchestrator(backtest_runner)
        
    def create_portfolio_orchestrator(self):
        """
        Create portfolio orchestrator with dependencies
        """
        portfolio = self.container.get("portfolio")
        risk_guard = self.container.get("risk_guard")
        return PortfolioOrchestrator(portfolio, risk_guard)
        
    def create_market_data_coordinator(self):
        """
        Create market data coordinator with dependencies
        """
        bars_port = self.container.get("bars_port")
        ticks_port = self.container.get("ticks_port")
        return MarketDataCoordinator(bars_port, ticks_port)
        
    def create_broker_coordinator(self):
        """
        Create broker coordinator with dependencies
        """
        orders_port = self.container.get("orders_port")
        fills_port = self.container.get("fills_port")
        positions_port = self.container.get("positions_port")
        return BrokerCoordinator(orders_port, fills_port, positions_port)
        
    def create_risk_coordinator(self):
        """
        Create risk coordinator with dependencies
        """
        risk_guard = self.container.get("risk_guard")
        risk_metrics = self.container.get("risk_metrics")
        return RiskCoordinator(risk_guard, risk_metrics)