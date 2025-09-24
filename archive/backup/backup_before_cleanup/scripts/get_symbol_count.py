#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple script to get the number of symbols using the centralized database framework.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.infrastructure.database_manager import get_symbol_count, get_symbol_list

def main():
    """Get and display the number of symbols."""
    print("🔍 Getting symbol count using centralized database framework...")
    
    try:
        # Get symbol count
        count = get_symbol_count()
        print(f"✅ Number of symbols found: {count}")
        
        # Get symbol list
        symbols = get_symbol_list()
        print(f"📋 First 10 symbols: {symbols[:10]}")
        print(f"📋 Last 10 symbols: {symbols[-10:]}")
        
        print("\n✅ Symbol count retrieved successfully!")
        
    except Exception as e:
        print(f"❌ Failed to get symbol count: {e}")
        return False
        
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)