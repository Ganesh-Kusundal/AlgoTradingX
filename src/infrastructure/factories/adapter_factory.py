#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Adapter Factory Implementation

Infrastructure adapter wiring
"""

from src.infrastructure.adapters.market_data.duckdb_bars_adapter import DuckDBBarsAdapter
from src.infrastructure.adapters.market_data.live_ticks_adapter import LiveTicksAdapter
from src.infrastructure.adapters.brokers.orders_adapter import OrdersAdapter
from src.infrastructure.adapters.brokers.fills_adapter import FillsAdapter
from src.infrastructure.adapters.brokers.positions_adapter import PositionsAdapter
from src.infrastructure.adapters.risk.risk_guard_impl import RiskGuardImpl

class AdapterFactory:
    def __init__(self, container):
        self.container = container
        
    def create_duckdb_bars_adapter(self):
        """
        Create DuckDB bars adapter
        """
        db_connection = self.container.get("db_connection")
        return DuckDBBarsAdapter(db_connection)
        
    def create_live_ticks_adapter(self):
        """
        Create live ticks adapter
        """
        data_feed = self.container.get("data_feed")
        return LiveTicksAdapter(data_feed)
        
    def create_orders_adapter(self):
        """
        Create orders adapter
        """
        broker_api = self.container.get("broker_api", None)
        return OrdersAdapter(broker_api)
        
    def create_fills_adapter(self):
        """
        Create fills adapter
        """
        broker_api = self.container.get("broker_api", None)
        return FillsAdapter(broker_api)
        
    def create_positions_adapter(self):
        """
        Create positions adapter
        """
        broker_api = self.container.get("broker_api", None)
        return PositionsAdapter(broker_api)
        
    def create_risk_guard_adapter(self):
        """
        Create risk guard adapter
        """
        risk_profile = self.container.get("risk_profile")
        return RiskGuardImpl(risk_profile)