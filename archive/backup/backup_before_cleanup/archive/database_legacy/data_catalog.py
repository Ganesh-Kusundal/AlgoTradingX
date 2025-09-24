#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Meta catalog for data management.
"""

import pandas as pd
import duckdb
import logging
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class DataCatalog:
    """Meta catalog for managing data files and metadata."""
    
    def __init__(self, catalog_db_path: str = "data/meta/catalog.db"):
        """
        Initialize data catalog.
        
        Args:
            catalog_db_path: Path to catalog database
        """
        self.catalog_db_path = Path(catalog_db_path)
        self.catalog_db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = None
        self._init_catalog()
        
    def _init_catalog(self):
        """Initialize catalog database."""
        try:
            self.conn = duckdb.connect(str(self.catalog_db_path))
            
            # Create tables
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS data_files (
                    symbol VARCHAR,
                    file_path VARCHAR,
                    resolution VARCHAR,
                    start_date TIMESTAMP,
                    end_date TIMESTAMP,
                    record_count INTEGER,
                    file_size_bytes BIGINT,
                    last_sync TIMESTAMP,
                    status VARCHAR,
                    PRIMARY KEY (symbol, resolution)
                )
            """)
            
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS data_quality (
                    symbol VARCHAR,
                    resolution VARCHAR,
                    missing_dates INTEGER,
                    duplicate_records INTEGER,
                    price_gaps INTEGER,
                    last_checked TIMESTAMP,
                    quality_score DOUBLE,
                    PRIMARY KEY (symbol, resolution)
                )
            """)
            
            logger.info("Data catalog initialized")
            
        except Exception as e:
            logger.error(f"Error initializing catalog: {e}")
            raise
            
    def scan_data_directory(self, data_dir: str = "data") -> List[Dict[str, Any]]:
        """
        Scan data directory and update catalog.
        
        Args:
            data_dir: Directory containing parquet files
            
        Returns:
            List of file information
        """
        data_path = Path(data_dir)
        parquet_files = list(data_path.glob('*_minute.parquet'))
        
        file_info_list = []
        
        for parquet_file in parquet_files:
            try:
                symbol = parquet_file.stem.replace('_minute', '')
                file_size = parquet_file.stat().st_size
                
                # Read basic info from parquet file
                df = pd.read_parquet(parquet_file, columns=['timestamp'] if pd.read_parquet(parquet_file, nrows=1).columns.tolist() else None)
                
                if not df.empty and 'timestamp' in df.columns:
                    start_date = df['timestamp'].min()
                    end_date = df['timestamp'].max()
                    record_count = len(df)
                    
                    file_info = {
                        'symbol': symbol,
                        'file_path': str(parquet_file),
                        'resolution': '1m',
                        'start_date': start_date,
                        'end_date': end_date,
                        'record_count': record_count,
                        'file_size_bytes': file_size,
                        'last_sync': datetime.now(),
                        'status': 'active'
                    }
                    
                    file_info_list.append(file_info)
                    
                    # Update catalog
                    self._update_catalog_entry(file_info)
                    
            except Exception as e:
                logger.error(f"Error processing {parquet_file}: {e}")
                continue
                
        logger.info(f"Scanned {len(file_info_list)} data files")
        return file_info_list
        
    def _update_catalog_entry(self, file_info: Dict[str, Any]):
        """
        Update catalog entry for a file.
        
        Args:
            file_info: File information dictionary
        """
        try:
            self.conn.execute("""
                INSERT OR REPLACE INTO data_files 
                (symbol, file_path, resolution, start_date, end_date, record_count, file_size_bytes, last_sync, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, [
                file_info['symbol'],
                file_info['file_path'],
                file_info['resolution'],
                file_info['start_date'],
                file_info['end_date'],
                file_info['record_count'],
                file_info['file_size_bytes'],
                file_info['last_sync'],
                file_info['status']
            ])
            
        except Exception as e:
            logger.error(f"Error updating catalog entry: {e}")
            
    def get_symbol_info(self, symbol: str) -> Dict[str, Any]:
        """
        Get information about a symbol.
        
        Args:
            symbol: Symbol to get info for
            
        Returns:
            Dictionary with symbol information
        """
        try:
            result = self.conn.execute("""
                SELECT * FROM data_files WHERE symbol = ?
            """, [symbol]).fetchdf()
            
            if not result.empty:
                row = result.iloc[0]
                return {
                    'symbol': row['symbol'],
                    'file_path': row['file_path'],
                    'resolution': row['resolution'],
                    'start_date': row['start_date'],
                    'end_date': row['end_date'],
                    'record_count': row['record_count'],
                    'file_size_bytes': row['file_size_bytes'],
                    'last_sync': row['last_sync'],
                    'status': row['status']
                }
                
            return {}
            
        except Exception as e:
            logger.error(f"Error getting symbol info: {e}")
            return {}
            
    def get_all_symbols(self) -> List[str]:
        """
        Get list of all symbols in catalog.
        
        Returns:
            List of symbol names
        """
        try:
            result = self.conn.execute("""
                SELECT DISTINCT symbol FROM data_files ORDER BY symbol
            """).fetchdf()
            
            return result['symbol'].tolist() if not result.empty else []
            
        except Exception as e:
            logger.error(f"Error getting symbol list: {e}")
            return []
            
    def get_data_quality_report(self, symbol: str = None) -> pd.DataFrame:
        """
        Get data quality report.
        
        Args:
            symbol: Optional symbol to filter by
            
        Returns:
            DataFrame with quality report
        """
        try:
            if symbol:
                query = """
                    SELECT df.symbol, df.resolution, df.record_count, dq.quality_score,
                           dq.missing_dates, dq.duplicate_records, dq.price_gaps
                    FROM data_files df
                    LEFT JOIN data_quality dq ON df.symbol = dq.symbol AND df.resolution = dq.resolution
                    WHERE df.symbol = ?
                    ORDER BY df.symbol
                """
                return self.conn.execute(query, [symbol]).fetchdf()
            else:
                query = """
                    SELECT df.symbol, df.resolution, df.record_count, dq.quality_score,
                           dq.missing_dates, dq.duplicate_records, dq.price_gaps
                    FROM data_files df
                    LEFT JOIN data_quality dq ON df.symbol = dq.symbol AND df.resolution = dq.resolution
                    ORDER BY df.symbol
                """
                return self.conn.execute(query).fetchdf()
                
        except Exception as e:
            logger.error(f"Error getting quality report: {e}")
            return pd.DataFrame()
            
    def update_data_quality(self, symbol: str, resolution: str, quality_info: Dict[str, Any]):
        """
        Update data quality information.
        
        Args:
            symbol: Symbol to update
            resolution: Data resolution
            quality_info: Quality information dictionary
        """
        try:
            self.conn.execute("""
                INSERT OR REPLACE INTO data_quality 
                (symbol, resolution, missing_dates, duplicate_records, price_gaps, last_checked, quality_score)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, [
                symbol,
                resolution,
                quality_info.get('missing_dates', 0),
                quality_info.get('duplicate_records', 0),
                quality_info.get('price_gaps', 0),
                datetime.now(),
                quality_info.get('quality_score', 1.0)
            ])
            
        except Exception as e:
            logger.error(f"Error updating data quality: {e}")
            
    def get_catalog_summary(self) -> Dict[str, Any]:
        """
        Get catalog summary statistics.
        
        Returns:
            Dictionary with summary statistics
        """
        try:
            # Total symbols
            total_symbols = self.conn.execute("SELECT COUNT(DISTINCT symbol) as count FROM data_files").fetchone()[0]
            
            # Total records
            total_records = self.conn.execute("SELECT SUM(record_count) as total FROM data_files").fetchone()[0] or 0
            
            # Date range
            date_range = self.conn.execute("""
                SELECT MIN(start_date) as min_date, MAX(end_date) as max_date FROM data_files
            """).fetchone()
            
            # File sizes
            total_size = self.conn.execute("SELECT SUM(file_size_bytes) as total FROM data_files").fetchone()[0] or 0
            
            return {
                'total_symbols': total_symbols,
                'total_records': total_records,
                'date_range': {
                    'start': date_range[0] if date_range[0] else None,
                    'end': date_range[1] if date_range[1] else None
                },
                'total_size_bytes': total_size,
                'total_size_gb': total_size / (1024**3)
            }
            
        except Exception as e:
            logger.error(f"Error getting catalog summary: {e}")
            return {}
            
    def close(self):
        """Close catalog connection."""
        if self.conn:
            self.conn.close()
            self.conn = None
            logger.info("Data catalog connection closed")


# Global instance
_data_catalog = None


def get_data_catalog() -> DataCatalog:
    """Get global data catalog instance."""
    global _data_catalog
    if _data_catalog is None:
        _data_catalog = DataCatalog()
    return _data_catalog


def initialize_catalog(data_dir: str = "data") -> DataCatalog:
    """
    Initialize and scan data catalog.
    
    Args:
        data_dir: Directory containing parquet files
        
    Returns:
        DataCatalog instance
    """
    catalog = get_data_catalog()
    catalog.scan_data_directory(data_dir)
    return catalog