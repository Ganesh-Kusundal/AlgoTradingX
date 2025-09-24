#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pure indicator functions for technical analysis."""

import numpy as np
import pandas as pd
from typing import List, Union, Optional, Tuple


def simple_moving_average(prices: Union[List[float], np.ndarray, pd.Series], period: int) -> np.ndarray:
    """
    Calculate Simple Moving Average (SMA).

    Args:
        prices: Array of prices
        period: Period for moving average

    Returns:
        Array of moving average values
    """
    if len(prices) < period:
        return np.array([])

    prices_array = np.asarray(prices, dtype=float)
    return np.convolve(prices_array, np.ones(period), 'valid') / period


def exponential_moving_average(prices: Union[List[float], np.ndarray, pd.Series], period: int) -> np.ndarray:
    """
    Calculate Exponential Moving Average (EMA).

    Args:
        prices: Array of prices
        period: Period for moving average

    Returns:
        Array of EMA values
    """
    if len(prices) < period:
        return np.array([])

    prices_array = np.asarray(prices, dtype=float)

    # Calculate multiplier
    multiplier = 2 / (period + 1)

    # Initialize EMA array
    ema = np.zeros(len(prices_array))
    ema[period - 1] = np.mean(prices_array[:period])

    # Calculate EMA
    for i in range(period, len(prices_array)):
        ema[i] = (prices_array[i] - ema[i - 1]) * multiplier + ema[i - 1]

    return ema


def weighted_moving_average(prices: Union[List[float], np.ndarray, pd.Series], period: int) -> np.ndarray:
    """
    Calculate Weighted Moving Average (WMA).

    Args:
        prices: Array of prices
        period: Period for moving average

    Returns:
        Array of WMA values
    """
    if len(prices) < period:
        return np.array([])

    prices_array = np.asarray(prices, dtype=float)

    # Create weights (more recent prices have higher weight)
    weights = np.arange(1, period + 1)

    # Calculate WMA for each window
    wma = np.zeros(len(prices_array) - period + 1)

    for i in range(len(wma)):
        window = prices_array[i:i + period]
        wma[i] = np.average(window, weights=weights)

    return wma


def relative_strength_index(prices: Union[List[float], np.ndarray, pd.Series], period: int = 14) -> np.ndarray:
    """
    Calculate Relative Strength Index (RSI).

    Args:
        prices: Array of prices
        period: Period for RSI calculation (default: 14)

    Returns:
        Array of RSI values
    """
    if len(prices) < period + 1:
        return np.array([])

    prices_array = np.asarray(prices, dtype=float)
    price_changes = np.diff(prices_array)

    # Calculate gains and losses
    gains = np.where(price_changes > 0, price_changes, 0)
    losses = np.where(price_changes < 0, -price_changes, 0)

    # Calculate average gains and losses using Wilder's smoothing
    avg_gain = np.zeros(len(gains))
    avg_loss = np.zeros(len(losses))

    # Initial values (simple average for first calculation)
    avg_gain[period - 1] = np.mean(gains[:period])
    avg_loss[period - 1] = np.mean(losses[:period])

    # Calculate smoothed averages
    for i in range(period, len(gains)):
        avg_gain[i] = (avg_gain[i - 1] * (period - 1) + gains[i]) / period
        avg_loss[i] = (avg_loss[i - 1] * (period - 1) + losses[i]) / period

    # Calculate RS and RSI
    rs = np.divide(avg_gain, avg_loss, out=np.zeros_like(avg_gain), where=avg_loss != 0)
    rsi = 100 - (100 / (1 + rs))

    return rsi


def bollinger_bands(
    prices: Union[List[float], np.ndarray, pd.Series],
    period: int = 20,
    std_dev_multiplier: float = 2.0
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Calculate Bollinger Bands.

    Args:
        prices: Array of prices
        period: Period for moving average (default: 20)
        std_dev_multiplier: Standard deviation multiplier (default: 2.0)

    Returns:
        Tuple of (middle_band, upper_band, lower_band)
    """
    if len(prices) < period:
        return np.array([]), np.array([]), np.array([])

    prices_array = np.asarray(prices, dtype=float)

    # Calculate middle band (SMA)
    middle_band = simple_moving_average(prices_array, period)

    # Calculate standard deviation for each window
    upper_band = np.zeros(len(middle_band))
    lower_band = np.zeros(len(middle_band))

    for i in range(len(middle_band)):
        start_idx = i
        end_idx = i + period
        window = prices_array[start_idx:end_idx]
        std_dev = np.std(window)
        upper_band[i] = middle_band[i] + (std_dev * std_dev_multiplier)
        lower_band[i] = middle_band[i] - (std_dev * std_dev_multiplier)

    return middle_band, upper_band, lower_band


def moving_average_convergence_divergence(
    prices: Union[List[float], np.ndarray, pd.Series],
    fast_period: int = 12,
    slow_period: int = 26,
    signal_period: int = 9
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Calculate MACD (Moving Average Convergence Divergence).

    Args:
        prices: Array of prices
        fast_period: Fast EMA period (default: 12)
        slow_period: Slow EMA period (default: 26)
        signal_period: Signal line EMA period (default: 9)

    Returns:
        Tuple of (macd_line, signal_line, histogram)
    """
    if len(prices) < slow_period:
        return np.array([]), np.array([]), np.array([])

    prices_array = np.asarray(prices, dtype=float)

    # Calculate fast and slow EMAs
    fast_ema = exponential_moving_average(prices_array, fast_period)
    slow_ema = exponential_moving_average(prices_array, slow_period)

    # Calculate MACD line (fast EMA - slow EMA)
    macd_line = fast_ema[slow_period - fast_period:] - slow_ema

    # Calculate signal line (EMA of MACD line)
    signal_line = exponential_moving_average(macd_line, signal_period)

    # Calculate histogram (MACD line - signal line)
    histogram = macd_line[signal_period - 1:] - signal_line

    # Adjust arrays to same length
    min_length = min(len(macd_line), len(signal_line), len(histogram))
    macd_line = macd_line[:min_length]
    signal_line = signal_line[:min_length]
    histogram = histogram[:min_length]

    return macd_line, signal_line, histogram


def average_true_range(
    high: Union[List[float], np.ndarray, pd.Series],
    low: Union[List[float], np.ndarray, pd.Series],
    close: Union[List[float], np.ndarray, pd.Series],
    period: int = 14
) -> np.ndarray:
    """
    Calculate Average True Range (ATR).

    Args:
        high: Array of high prices
        low: Array of low prices
        close: Array of close prices
        period: Period for ATR calculation (default: 14)

    Returns:
        Array of ATR values
    """
    if len(high) != len(low) or len(high) != len(close):
        raise ValueError("High, low, and close arrays must have the same length")

    if len(high) < period + 1:
        return np.array([])

    high_array = np.asarray(high, dtype=float)
    low_array = np.asarray(low, dtype=float)
    close_array = np.asarray(close, dtype=float)

    # Calculate True Range
    tr1 = high_array[1:] - low_array[1:]  # Current high - current low
    tr2 = np.abs(high_array[1:] - close_array[:-1])  # Current high - previous close
    tr3 = np.abs(low_array[1:] - close_array[:-1])   # Current low - previous close

    true_range = np.maximum(np.maximum(tr1, tr2), tr3)

    # Calculate ATR using Wilder's smoothing
    atr = np.zeros(len(true_range))
    atr[period - 1] = np.mean(true_range[:period])

    for i in range(period, len(true_range)):
        atr[i] = (atr[i - 1] * (period - 1) + true_range[i]) / period

    return atr


def stochastic_oscillator(
    high: Union[List[float], np.ndarray, pd.Series],
    low: Union[List[float], np.ndarray, pd.Series],
    close: Union[List[float], np.ndarray, pd.Series],
    k_period: int = 14,
    d_period: int = 3
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Calculate Stochastic Oscillator.

    Args:
        high: Array of high prices
        low: Array of low prices
        close: Array of close prices
        k_period: Period for %K calculation (default: 14)
        d_period: Period for %D calculation (default: 3)

    Returns:
        Tuple of (%K_line, %D_line)
    """
    if len(high) != len(low) or len(high) != len(close):
        raise ValueError("High, low, and close arrays must have the same length")

    if len(high) < k_period:
        return np.array([]), np.array([])

    high_array = np.asarray(high, dtype=float)
    low_array = np.asarray(low, dtype=float)
    close_array = np.asarray(close, dtype=float)

    # Calculate %K
    k_values = np.zeros(len(close_array) - k_period + 1)

    for i in range(len(k_values)):
        start_idx = i
        end_idx = i + k_period

        highest_high = np.max(high_array[start_idx:end_idx])
        lowest_low = np.min(low_array[start_idx:end_idx])
        current_close = close_array[end_idx - 1]

        if highest_high - lowest_low != 0:
            k_values[i] = 100 * (current_close - lowest_low) / (highest_high - lowest_low)
        else:
            k_values[i] = 50  # Neutral value when no price movement

    # Calculate %D (SMA of %K)
    d_values = simple_moving_average(k_values, d_period)

    return k_values, d_values


def williams_percent_r(
    high: Union[List[float], np.ndarray, pd.Series],
    low: Union[List[float], np.ndarray, pd.Series],
    close: Union[List[float], np.ndarray, pd.Series],
    period: int = 14
) -> np.ndarray:
    """
    Calculate Williams %R oscillator.

    Args:
        high: Array of high prices
        low: Array of low prices
        close: Array of close prices
        period: Period for calculation (default: 14)

    Returns:
        Array of Williams %R values
    """
    if len(high) != len(low) or len(high) != len(close):
        raise ValueError("High, low, and close arrays must have the same length")

    if len(high) < period:
        return np.array([])

    high_array = np.asarray(high, dtype=float)
    low_array = np.asarray(low, dtype=float)
    close_array = np.asarray(close, dtype=float)

    # Calculate Williams %R
    williams_r = np.zeros(len(close_array) - period + 1)

    for i in range(len(williams_r)):
        start_idx = i
        end_idx = i + period

        highest_high = np.max(high_array[start_idx:end_idx])
        lowest_low = np.min(low_array[start_idx:end_idx])
        current_close = close_array[end_idx - 1]

        if highest_high - lowest_low != 0:
            williams_r[i] = -100 * (highest_high - current_close) / (highest_high - lowest_low)
        else:
            williams_r[i] = -50  # Neutral value

    return williams_r


def commodity_channel_index(
    high: Union[List[float], np.ndarray, pd.Series],
    low: Union[List[float], np.ndarray, pd.Series],
    close: Union[List[float], np.ndarray, pd.Series],
    period: int = 20
) -> np.ndarray:
    """
    Calculate Commodity Channel Index (CCI).

    Args:
        high: Array of high prices
        low: Array of low prices
        close: Array of close prices
        period: Period for calculation (default: 20)

    Returns:
        Array of CCI values
    """
    if len(high) != len(low) or len(high) != len(close):
        raise ValueError("High, low, and close arrays must have the same length")

    if len(high) < period:
        return np.array([])

    high_array = np.asarray(high, dtype=float)
    low_array = np.asarray(low, dtype=float)
    close_array = np.asarray(close, dtype=float)

    # Calculate Typical Price
    typical_price = (high_array + low_array + close_array) / 3

    # Calculate Simple Moving Average of Typical Price
    sma_typical_price = simple_moving_average(typical_price, period)

    # Calculate Mean Deviation
    mean_deviation = np.zeros(len(sma_typical_price))

    for i in range(len(mean_deviation)):
        start_idx = i
        end_idx = i + period
        window = typical_price[start_idx:end_idx]
        mean_deviation[i] = np.mean(np.abs(window - sma_typical_price[i]))

    # Calculate CCI
    cci = np.zeros(len(mean_deviation))

    for i in range(len(cci)):
        if mean_deviation[i] != 0:
            cci[i] = (typical_price[i + period - 1] - sma_typical_price[i]) / (0.015 * mean_deviation[i])
        else:
            cci[i] = 0

    return cci
