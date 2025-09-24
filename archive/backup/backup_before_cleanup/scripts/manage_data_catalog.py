#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script to initialize and manage the data catalog.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.database.data_catalog import initialize_catalog, get_data_catalog
import pandas as pd

def main():
    """Main function to demonstrate data catalog usage."""
    print("📊 Initializing Data Catalog")
    print("=" * 50)
    
    try:
        # Initialize catalog
        catalog = initialize_catalog("data")
        print("✅ Catalog initialized and data directory scanned")
        
        # Get catalog summary
        summary = catalog.get_catalog_summary()
        print(f"\n📈 Catalog Summary:")
        print(f"  Total Symbols: {summary['total_symbols']}")
        print(f"  Total Records: {summary['total_records']:,}")
        print(f"  Data Range: {summary['date_range']['start']} to {summary['date_range']['end']}")
        print(f"  Total Size: {summary['total_size_gb']:.2f} GB")
        
        # Get list of symbols
        symbols = catalog.get_all_symbols()
        print(f"\n📋 Symbols ({len(symbols)} total):")
        print(f"  First 10: {symbols[:10]}")
        print(f"  Last 10: {symbols[-10:]}")
        
        # Get information for first symbol
        if symbols:
            first_symbol = symbols[0]
            symbol_info = catalog.get_symbol_info(first_symbol)
            print(f"\n🔍 Information for {first_symbol}:")
            for key, value in symbol_info.items():
                print(f"  {key}: {value}")
        
        # Get quality report
        quality_report = catalog.get_data_quality_report()
        print(f"\n🔍 Data Quality Report:")
        if not quality_report.empty:
            print(quality_report.head(10))
        else:
            print("  No quality data available")
        
        print("\n✅ Data catalog demonstration completed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        # Close catalog
        catalog = get_data_catalog()
        catalog.close()
        
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)