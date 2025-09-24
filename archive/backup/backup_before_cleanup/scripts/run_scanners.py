#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# run_scanners.py - Run scanners on loaded data

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.infrastructure.database_manager import get_database_manager().execute_custom_query
from src.scanners.volume_spike_scanner import detect_volume_spikes
from src.scanners.support_resistance_scanner import detect_support_resistance
import argparse
import duckdb

def main():
    parser = argparse.ArgumentParser(description="Run scanners on symbol data.")
    parser.add_argument('--symbol', required=True, help="Symbol to scan")
    parser.add_argument('--start-date', default='2023-01-01', help="Start date for data")
    parser.add_argument('--end-date', default='2023-01-31', help="End date for data")
    parser.add_argument('--target-date', default='2023-01-03', help="Target date for S/R levels")
    args = parser.parse_args()
    
    # Query data for period
    sql = f"""
    SELECT * FROM "{args.symbol}"
    WHERE DATE(timestamp) BETWEEN '{args.start_date}' AND '{args.end_date}'
    ORDER BY timestamp ASC
    """
    df = get_database_manager().execute_custom_query(sql)
    
    if df.empty:
        print(f"No data for {args.symbol} in range.")
        return
    
    print(f"Loaded {len(df)} bars for {args.symbol} from {args.start_date} to {args.end_date}")
    
    # Run volume spike scanner
    spikes = detect_volume_spikes(args.symbol, 2.0, 20)
    print(f"Volume spikes: {len(spikes)}")
    if not spikes.empty:
        print(spikes.head())
    
    # Run support/resistance scanner
    sr_levels = detect_support_resistance(args.symbol, args.target_date, 20, 5)
    print(f"Support levels for {args.target_date}: {sr_levels['support_levels']}")
    print(f"Resistance levels for {args.target_date}: {sr_levels['resistance_levels']}")
    if not sr_levels['data_summary'].empty:
        print("Data summary:\n", sr_levels['data_summary'])

if __name__ == "__main__":
    main()