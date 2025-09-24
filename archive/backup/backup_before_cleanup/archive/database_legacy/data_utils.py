#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Data utilities for handling parquet files and data processing.
"""

import pandas as pd
import logging
from pathlib import Path
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


def load_parquet(data_dir: str, symbol: str) -> pd.DataFrame:
    """
    Load parquet file for a symbol.
    
    Args:
        data_dir: Directory containing parquet files
        symbol: Symbol to load data for
        
    Returns:
        DataFrame with symbol data
    """
    path = f"{data_dir}/{symbol}_minute.parquet"
    try:
        return pd.read_parquet(path)
    except FileNotFoundError:
        logger.error(f"File not found: {path}")
        raise


def handle_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove duplicate timestamps.
    
    Args:
        df: DataFrame to process
        
    Returns:
        DataFrame with duplicates removed
    """
    initial_len = len(df)
    df = df.drop_duplicates(subset=['timestamp'], keep='last')
    if len(df) < initial_len:
        logger.info(f"Removed {initial_len - len(df)} duplicates")
    return df


def calculate_moving_averages(df: pd.DataFrame, short: int = 50, long: int = 200) -> pd.DataFrame:
    """
    Calculate moving averages.
    
    Args:
        df: DataFrame with price data
        short: Short window for moving average
        long: Long window for moving average
        
    Returns:
        DataFrame with moving averages added
    """
    df['short_ma'] = df['close'].rolling(window=short).mean()
    df['long_ma'] = df['close'].rolling(window=long).mean()
    return df


def verify_parquet_files(data_dir: str = 'data') -> Dict[str, Any]:
    """
    Verify all *_minute.parquet files exist and have data.
    
    Args:
        data_dir: Directory containing parquet files
        
    Returns:
        Dictionary with verification results
    """
    data_path = Path(data_dir)
    parquet_files = list(data_path.glob('*_minute.parquet'))
    
    results = {
        'total_files': len(parquet_files),
        'valid_files': 0,
        'invalid_files': [],
        'total_records': 0
    }
    
    for parquet_file in parquet_files:
        try:
            df = pd.read_parquet(parquet_file)
            if not df.empty and 'timestamp' in df.columns:
                results['valid_files'] += 1
                results['total_records'] += len(df)
            else:
                results['invalid_files'].append(str(parquet_file))
        except Exception as e:
            logger.error(f"Error reading {parquet_file}: {e}")
            results['invalid_files'].append(str(parquet_file))
            
    return results


def get_data_summary(data_dir: str = 'data') -> Dict[str, Any]:
    """
    Get summary of all data files.
    
    Args:
        data_dir: Directory containing parquet files
        
    Returns:
        Dictionary with data summary
    """
    data_path = Path(data_dir)
    parquet_files = list(data_path.glob('*_minute.parquet'))
    
    summary = {
        'symbols': [],
        'total_symbols': 0,
        'date_range': {},
        'record_counts': {}
    }
    
    all_dates = []
    
    for parquet_file in parquet_files:
        symbol = parquet_file.stem.replace('_minute', '')
        summary['symbols'].append(symbol)
        
        try:
            df = pd.read_parquet(parquet_file)
            if not df.empty:
                summary['record_counts'][symbol] = len(df)
                if 'timestamp' in df.columns:
                    min_date = df['timestamp'].min()
                    max_date = df['timestamp'].max()
                    all_dates.extend([min_date, max_date])
                    summary['date_range'][symbol] = {
                        'start': min_date,
                        'end': max_date
                    }
        except Exception as e:
            logger.error(f"Error processing {parquet_file}: {e}")
            
    summary['total_symbols'] = len(summary['symbols'])
    if all_dates:
        summary['overall_date_range'] = {
            'start': min(all_dates),
            'end': max(all_dates)
        }
        
    return summary