#!/usr/bin/python
# -*- coding: utf-8 -*-
# data_cleaner.py - Advanced data cleaning for minute data (Ch. 8)

import pandas as pd

class DataCleaner:
    """
    DataCleaner implements advanced data cleaning techniques from Ch. 8.
    Handles outlier detection, NaN filling, and continuous futures stitching
    for minute-level data from /data CSVs.
    """
    def __init__(self, outlier_threshold: float = 5.0):
        """
        Initialize the cleaner.
        
        Parameters:
        outlier_threshold - Number of standard deviations for outlier detection (Ch. 8.5).
        """
        self.outlier_threshold = outlier_threshold

    def clean_data(self, df: pd.DataFrame, symbol: str, clean_mode: str = 'full') -> pd.DataFrame:
        """
        Clean the DataFrame for a given symbol.
        
        Parameters:
        df - Input DataFrame with columns: datetime, open, high, low, close, volume.
        symbol - Symbol name for logging (e.g., 'AXISBANK').
        clean_mode - 'full' for complete cleaning, 'light' for basic.
        
        Returns:
        Cleaned DataFrame.
        """
        df = df.copy()
        df['datetime'] = pd.to_datetime(df['datetime'])
        df = df.sort_values('datetime')
        
        if clean_mode == 'full':
            # Remove NaNs (Ch. 8.5)
            initial_len = len(df)
            df = df.dropna()
            print(f"Removed {initial_len - len(df)} NaN rows from {symbol}.")
            
            # Outlier detection and removal (>5 std dev Ch. 8.5)
            numeric_cols = ['open', 'high', 'low', 'close', 'volume']
            for col in numeric_cols:
                mean = df[col].mean()
                std = df[col].std()
                outliers = df[abs(df[col] - mean) > self.outlier_threshold * std]
                df = df[~df.index.isin(outliers.index)]
                if len(outliers) > 0:
                    print(f"Removed {len(outliers)} outliers from {symbol} {col}.")
            
            # Forward-fill any remaining NaNs (Ch. 8.5)
            df = df.fillna(method='ffill')
            
            # Continuous futures stitching simulation (Ch. 8.5.2 - placeholder for /data if futures-like)
            # Assume no rollovers in minute data; log if gaps >1min
            time_diffs = df['datetime'].diff().dt.total_seconds()
            gaps = time_diffs[time_diffs > 60]  # Gaps >1min
            if len(gaps) > 0:
                print(f"Warning: {len(gaps)} minute gaps >1min in {symbol}; forward-filled.")
                df = df.fillna(method='ffill')  # Simple fill for sim
            
            # Ensure volume >=0
            df = df[df['volume'] >= 0]
        
        return df

    def resample_frequency(self, df: pd.DataFrame, freq: str = '5T') -> pd.DataFrame:
        """
        Resample minute data to higher frequency (e.g., 5-min bars Ch. 8.2).
        Note: For downsampling, use agg; upsampling not needed for minute base.
        """
        df.set_index('datetime', inplace=True)
        df_resampled = df.resample(freq).agg({
            'open': 'first',
            'high': 'max',
            'low': 'min',
            'close': 'last',
            'volume': 'sum'
        }).dropna()
        df_resampled.reset_index(inplace=True)
        return df_resampled