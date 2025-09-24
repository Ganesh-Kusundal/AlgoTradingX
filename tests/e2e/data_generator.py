#!/usr/bin/env python3
"""
E2E Test Data Generator
Generates realistic market data for end-to-end testing
"""

import pandas as pd
import numpy as np
import duckdb
from datetime import datetime, timedelta
from pathlib import Path
import os
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


class MarketDataGenerator:
    """Generates realistic market data for E2E testing."""
    
    def __init__(self, symbols: List[str] = None):
        self.symbols = symbols or ['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'AMZN']
        self.data_dir = Path('tests/e2e/data')
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_ohlcv_data(self, 
                          start_date: str = '2023-01-01',
                          end_date: str = '2023-12-31',
                          frequency: str = '1D') -> pd.DataFrame:
        """Generate realistic OHLCV data for all symbols."""
        
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        
        all_data = []
        
        for symbol in self.symbols:
            logger.info(f"Generating data for {symbol}")
            
            # Generate date range
            dates = pd.date_range(start=start, end=end, freq=frequency)
            
            # Generate realistic price data
            np.random.seed(hash(symbol) % 2**32)  # Consistent but different for each symbol
            
            # Starting price (realistic range)
            base_price = np.random.uniform(50, 500)
            
            # Generate price movements (random walk with trend)
            returns = np.random.normal(0.0005, 0.02, len(dates))  # Small positive trend
            prices = [base_price]
            
            for ret in returns[1:]:
                new_price = prices[-1] * (1 + ret)
                prices.append(max(new_price, 1.0))  # Ensure positive prices
            
            # Generate OHLC from close prices
            data = []
            for i, (date, close) in enumerate(zip(dates, prices)):
                # Generate realistic OHLC relationships
                volatility = close * 0.01  # 1% daily volatility
                
                high = close + np.random.uniform(0, volatility)
                low = close - np.random.uniform(0, volatility)
                open_price = close + np.random.uniform(-volatility/2, volatility/2)
                
                # Ensure OHLC relationships are valid
                high = max(high, open_price, close)
                low = min(low, open_price, close)
                
                # Generate volume (correlated with price movement)
                base_volume = np.random.uniform(1000000, 10000000)
                volume_multiplier = 1 + abs(ret) * 10  # Higher volume on big moves
                volume = int(base_volume * volume_multiplier)
                
                data.append({
                    'symbol': symbol,
                    'timestamp': date,
                    'open': round(open_price, 2),
                    'high': round(high, 2),
                    'low': round(low, 2),
                    'close': round(close, 2),
                    'volume': volume
                })
            
            all_data.extend(data)
        
        df = pd.DataFrame(all_data)
        df = df.sort_values(['symbol', 'timestamp'])
        
        logger.info(f"Generated {len(df)} records for {len(self.symbols)} symbols")
        return df
    
    def create_duckdb_database(self, df: pd.DataFrame, db_path: str = 'tests/e2e/data/robust_ohlcv.db'):
        """Create DuckDB database with the generated data."""
        
        # Remove existing database
        if os.path.exists(db_path):
            os.remove(db_path)
        
        # Create DuckDB connection
        conn = duckdb.connect(db_path)
        
        # Create table and insert data
        conn.execute("""
            CREATE TABLE ohlcv (
                symbol VARCHAR,
                timestamp TIMESTAMP,
                open DECIMAL(10,2),
                high DECIMAL(10,2),
                low DECIMAL(10,2),
                close DECIMAL(10,2),
                volume BIGINT
            )
        """)
        
        # Insert data
        conn.execute("INSERT INTO ohlcv SELECT * FROM df")
        
        # Create indexes for better performance
        conn.execute("CREATE INDEX idx_symbol_timestamp ON ohlcv(symbol, timestamp)")
        conn.execute("CREATE INDEX idx_timestamp ON ohlcv(timestamp)")
        
        # Verify data
        result = conn.execute("SELECT COUNT(*) FROM ohlcv").fetchone()
        logger.info(f"Created database with {result[0]} records")
        
        # Show sample data
        sample = conn.execute("SELECT * FROM ohlcv ORDER BY symbol, timestamp LIMIT 5").fetchall()
        logger.info(f"Sample data: {sample}")
        
        conn.close()
        return db_path
    
    def generate_test_data(self, 
                          start_date: str = '2023-01-01',
                          end_date: str = '2023-12-31') -> str:
        """Generate complete test dataset and return database path."""
        
        logger.info("Generating E2E test data...")
        
        # Generate OHLCV data
        df = self.generate_ohlcv_data(start_date, end_date)
        
        # Create DuckDB database
        db_path = self.create_duckdb_database(df)
        
        logger.info(f"E2E test data generated at: {db_path}")
        return db_path


def create_e2e_test_data(symbols: List[str] = None, 
                        start_date: str = '2023-01-01',
                        end_date: str = '2023-12-31') -> str:
    """Convenience function to create E2E test data."""
    
    generator = MarketDataGenerator(symbols)
    return generator.generate_test_data(start_date, end_date)


if __name__ == '__main__':
    # Generate test data when run directly
    logging.basicConfig(level=logging.INFO)
    create_e2e_test_data()