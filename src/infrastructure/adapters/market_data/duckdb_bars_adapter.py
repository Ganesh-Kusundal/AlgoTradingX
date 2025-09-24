#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DuckDB Bars Adapter

BarsPort impl with windowed queries
"""

from src.domains.market_data.interfaces.bars_port import BarsPort
from src.domains.market_data.models.bar import Bar
import duckdb

class DuckDBBarsAdapter(BarsPort):
    def __init__(self, db_connection):
        self.db = db_connection
        
    def get_bars(self, symbol_id, window):
        """
        Get bars for symbol within time window
        """
        query = """
        SELECT * FROM bars 
        WHERE symbol_id = ? 
        AND timestamp BETWEEN ? AND ?
        ORDER BY timestamp
        """
        # Implementation here
        return []
        
    def stream_bars(self, symbol_id):
        """
        Stream bars for symbol
        """
        # Implementation here
        pass