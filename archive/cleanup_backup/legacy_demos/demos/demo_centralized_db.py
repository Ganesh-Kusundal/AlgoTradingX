#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Utility script to demonstrate the centralized database framework.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.infrastructure.database_manager import get_database_manager, get_symbol_count, get_symbol_list
import pandas as pd

def main():
    """Main function to demonstrate the centralized database framework."""
    print("🚀 Centralized Database Framework Demo")
    print("=" * 50)
    
    # Simple functions to get symbol information
    print("📊 Getting symbol information...")
    symbol_count = get_symbol_count()
    symbol_list = get_symbol_list()
    
    print(f"Total symbols found: {symbol_count}")
    print(f"First 10 symbols: {symbol_list[:10]}")
    print(f"Last 10 symbols: {symbol_list[-10:]}")
    
    # Using the database manager for more detailed operations
    print("\n🔍 Detailed database analysis...")
    with get_database_manager() as db:
        # Mount all parquet data
        db.mount_parquet_data()
        
        # Get detailed symbol information
        print("\n📈 Symbol Information:")
        symbol_info = db.get_symbol_info()
        print(symbol_info.head(10))
        
        # Show some statistics
        print(f"\n📈 Database Statistics:")
        print(f"  Total symbols: {len(symbol_list)}")
        print(f"  Symbols with data: {len(symbol_info)}")
        
        if not symbol_info.empty:
            total_records = symbol_info['record_count'].sum()
            avg_records = symbol_info['record_count'].mean()
            print(f"  Total records: {total_records:,}")
            print(f"  Average records per symbol: {avg_records:,.0f}")
            
            # Show top 5 symbols by record count
            top_symbols = symbol_info.nlargest(5, 'record_count')
            print(f"\n🏆 Top 5 symbols by record count:")
            for _, row in top_symbols.iterrows():
                print(f"  {row['symbol']}: {row['record_count']:,} records")
        
        # Demonstrate a query
        print(f"\n🔍 Sample Query:")
        if len(symbol_list) > 0:
            sample_symbol = symbol_list[0]
            try:
                # Query the first 5 records of the first symbol
                result = db.query(f"SELECT * FROM '{sample_symbol}' LIMIT 5")
                print(f"First 5 records for {sample_symbol}:")
                print(result)
            except Exception as e:
                print(f"Query failed: {e}")

    print("\n✅ Demo completed successfully!")

if __name__ == "__main__":
    main()