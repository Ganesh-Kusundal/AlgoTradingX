#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Example demonstrating the centralized database framework for algorithmic trading.

This example shows how to use the new centralized database access framework
that exclusively references the data folder and maintains data integrity.
"""

import logging
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.infrastructure.database_manager import get_database_manager

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def demonstrate_centralized_db():
    """Demonstrate the centralized database framework."""
    print("🚀 Centralized Database Framework Example")
    print("=" * 50)
    
    # Initialize the centralized database manager
    with get_database_manager() as db:
        print("✅ Database manager initialized")
        
        # Mount all parquet data from the data folder
        print("\n📂 Mounting parquet data from data folder...")
        db.mount_parquet_data()
        print("✅ Parquet data mounted successfully")
        
        # Get list of available symbols
        print("\n📋 Available symbols:")
        symbols = db.get_symbols()
        print(f"Found {len(symbols)} symbols")
        print(f"First 10: {symbols[:10]}")
        print(f"Last 10: {symbols[-10:]}")
        
        # Get detailed information about symbols
        print("\n📊 Symbol information:")
        symbol_info = db.get_symbol_info()
        print(symbol_info.head(10))
        
        # Generate data quality report
        print("\n🔍 Data quality report:")
        quality_report = db.get_data_quality_report()
        for key, value in quality_report.items():
            print(f"   {key}: {value}")
        
        # Demonstrate querying data
        print("\n🔍 Sample data queries:")
        if symbols:
            # Query first symbol
            sample_symbol = symbols[0]
            print(f"\nFirst 5 records for {sample_symbol}:")
            try:
                result = db.query(f"SELECT * FROM '{sample_symbol}' LIMIT 5")
                print(result)
            except Exception as e:
                print(f"Query failed: {e}")
            
            # Query with date range
            print(f"\nRecent records for {sample_symbol}:")
            try:
                result = db.query(f"""
                    SELECT date, open, high, low, close, volume 
                    FROM '{sample_symbol}' 
                    ORDER BY date DESC 
                    LIMIT 5
                """)
                print(result)
            except Exception as e:
                print(f"Query failed: {e}")
        
        print("\n✅ Centralized database demonstration completed!")

def query_specific_data():
    """Example of querying specific data using the centralized framework."""
    print("\n🔍 Specific Data Query Example")
    print("=" * 50)
    
    with get_database_manager() as db:
        # Mount data
        db.mount_parquet_data()
        
        # Get symbols
        symbols = db.get_symbols()
        
        if symbols:
            # Example: Query data for a specific symbol with conditions
            symbol = symbols[0]  # Use first symbol as example
            print(f"Querying data for {symbol}...")
            
            try:
                # Example query: Get high volume days
                result = db.query(f"""
                    SELECT date, volume, close
                    FROM '{symbol}'
                    WHERE volume > (
                        SELECT AVG(volume) * 1.5 
                        FROM '{symbol}'
                    )
                    ORDER BY volume DESC
                    LIMIT 5
                """)
                
                print(f"High volume days for {symbol}:")
                print(result)
                
            except Exception as e:
                print(f"Query failed: {e}")
        
        print("\n✅ Specific data query example completed!")

if __name__ == '__main__':
    print("🎯 Centralized Database Framework Examples")
    print("This demonstrates the new centralized database access framework")
    print("that exclusively uses the data folder for all operations.")
    print()
    
    # Run examples
    demonstrate_centralized_db()
    query_specific_data()
    
    print("\n✅ All examples completed!")
    print("The centralized database framework provides:")
    print("  - Single point of access for all database operations")
    print("  - Exclusive use of the data folder for data references")
    print("  - Improved data integrity and consistency")
    print("  - Simplified querying interface")