#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Database Configuration

DuckDB connection + performance tuning
"""

class DatabaseConfig:
    def __init__(self):
        self.db_path = "data/trading.db"
        self.connection_pool_size = 10
        self.enable_compression = True
        self.memory_limit = "1GB"
        
    def get_connection_string(self):
        """
        Get DuckDB connection string with performance settings
        """
        return f"duckdb://{self.db_path}?memory_limit={self.memory_limit}"
        
    def get_pool_config(self):
        """
        Get connection pool configuration
        """
        return {
            "pool_size": self.connection_pool_size,
            "max_overflow": 5
        }