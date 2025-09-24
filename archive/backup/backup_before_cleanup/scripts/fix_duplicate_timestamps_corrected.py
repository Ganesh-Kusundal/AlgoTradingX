#!/usr/bin/python
# -*- coding: utf-8 -*-
# fix_duplicate_timestamps_corrected.py - Corrected version to fix duplicate timestamps

import duckdb
import pandas as pd
from pathlib import Path
import logging
import time
import shutil

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def fix_duplicate_timestamps():
    """Fix the critical duplicate timestamp issue in the database."""
    logger.info("=== FIXING CRITICAL DUPLICATE TIMESTAMP ISSUE ===")
    
    # Database paths
    db_path = Path("../data/duckdb/ohlcv.db")
    fixed_db_path = Path("../data/duckdb/ohlcv_fixed.db")
    
    # Check if database exists
    if not db_path.exists():
        logger.error(f"Database not found: {db_path}")
        return False
    
    logger.info(f"Database size: {db_path.stat().st_size / (1024**3):.1f}GB")
    
    # Connect to database
    logger.info("Connecting to database...")
    conn = duckdb.connect(str(db_path))
    
    # Check current state
    logger.info("Analyzing current database state...")
    total_records = conn.execute("SELECT COUNT(*) FROM ohlcv").fetchone()[0]
    unique_symbols = conn.execute("SELECT COUNT(DISTINCT symbol) FROM ohlcv").fetchone()[0]
    logger.info(f"Current state: {total_records:,} records, {unique_symbols:,} symbols")
    
    # Check for duplicates
    duplicate_check = conn.execute("""
        SELECT 
            symbol,
            COUNT(*) as total_records,
            COUNT(DISTINCT timestamp) as unique_timestamps,
            COUNT(*) - COUNT(DISTINCT timestamp) as duplicate_count
        FROM ohlcv
        GROUP BY symbol
        HAVING COUNT(*) != COUNT(DISTINCT timestamp)
        ORDER BY duplicate_count DESC
        LIMIT 5
    """).fetchdf()
    
    if len(duplicate_check) > 0:
        logger.warning(f"Found {len(duplicate_check)} symbols with duplicates")
        for _, row in duplicate_check.iterrows():
            symbol = row['symbol']
            total = row['total_records']
            unique = row['unique_timestamps']
            duplicates = row['duplicate_count']
            logger.warning(f"  {symbol}: {total:,} total, {unique:,} unique, {duplicates:,} duplicates")
    else:
        logger.info("No duplicates found - database may already be clean")
        conn.close()
        return True
    
    # Close connection
    conn.close()
    
    # Create fixed database by copying and deduplicating
    logger.info("Creating fixed database...")
    
    # Remove existing fixed database if it exists
    if fixed_db_path.exists():
        fixed_db_path.unlink()
    
    # Copy original database to new location
    logger.info("Copying database to temporary location...")
    shutil.copy2(db_path, fixed_db_path)
    
    # Connect to both databases
    logger.info("Opening both databases for deduplication...")
    conn_orig = duckdb.connect(str(db_path))
    conn_fixed = duckdb.connect(str(fixed_db_path))
    
    # Check current fixed database state
    fixed_total_before = conn_fixed.execute("SELECT COUNT(*) FROM ohlcv").fetchone()[0]
    logger.info(f"Fixed database before deduplication: {fixed_total_before:,} records")
    
    # Create a new deduplicated table
    logger.info("Creating deduplicated table...")
    start_time = time.time()
    
    # Drop the original ohlcv table and recreate it deduplicated
    logger.info("Rebuilding table with deduplicated data...")
    conn_fixed.execute("DROP TABLE ohlcv")
    
    # Recreate table with deduplicated data
    conn_fixed.execute("""
        CREATE TABLE ohlcv AS 
        SELECT 
            symbol,
            timestamp,
            FIRST(open) as open,
            FIRST(high) as high,
            FIRST(low) as low,
            FIRST(close) as close,
            FIRST(volume) as volume
        FROM (SELECT * FROM original_ohlcv)
        GROUP BY symbol, timestamp
        ORDER BY symbol, timestamp
    """)
    
    fix_time = time.time() - start_time
    logger.info(f"Deduplication completed in {fix_time:.1f} seconds")
    
    # Verify fix
    logger.info("Verifying fix...")
    fixed_total_after = conn_fixed.execute("SELECT COUNT(*) FROM ohlcv").fetchone()[0]
    fixed_symbols_after = conn_fixed.execute("SELECT COUNT(DISTINCT symbol) FROM ohlcv").fetchone()[0]
    
    logger.info(f"Fixed database after deduplication: {fixed_total_after:,} records, {fixed_symbols_after:,} symbols")
    logger.info(f"Records removed: {fixed_total_before - fixed_total_after:,}")
    
    # Check for remaining duplicates
    remaining_duplicates = conn_fixed.execute("""
        SELECT 
            symbol,
            COUNT(*) as total_records,
            COUNT(DISTINCT timestamp) as unique_timestamps,
            COUNT(*) - COUNT(DISTINCT timestamp) as duplicate_count
        FROM ohlcv
        GROUP BY symbol
        HAVING COUNT(*) != COUNT(DISTINCT timestamp)
        ORDER BY duplicate_count DESC
        LIMIT 5
    """).fetchdf()
    
    if len(remaining_duplicates) > 0:
        logger.warning(f"Still found {len(remaining_duplicates)} symbols with duplicates after fix")
        for _, row in remaining_duplicates.iterrows():
            symbol = row['symbol']
            total = row['total_records']
            unique = row['unique_timestamps']
            duplicates = row['duplicate_count']
            logger.warning(f"  {symbol}: {total:,} total, {unique:,} unique, {duplicates:,} duplicates")
    else:
        logger.info("✅ No duplicates remaining in fixed database")
    
    # Create indexes
    logger.info("Creating indexes...")
    conn_fixed.execute("CREATE INDEX IF NOT EXISTS idx_timestamp_symbol ON ohlcv (timestamp, symbol)")
    conn_fixed.execute("CREATE INDEX IF NOT EXISTS idx_symbol ON ohlcv (symbol)")
    
    # Close connections
    conn_orig.close()
    conn_fixed.close()
    
    # Backup original and replace
    logger.info("Backing up original database...")
    backup_path = db_path.with_suffix(".db.backup")
    if backup_path.exists():
        backup_path.unlink()
    shutil.move(str(db_path), str(backup_path))
    
    logger.info("Installing fixed database...")
    shutil.move(str(fixed_db_path), str(db_path))
    
    reduction = fixed_total_before - fixed_total_after
    logger.info("✅ Duplicate timestamp issue FIXED")
    logger.info(f"✅ Database cleaned: {fixed_total_before:,} → {fixed_total_after:,} records")
    logger.info(f"✅ Reduction: {reduction:,} duplicate records removed ({reduction/fixed_total_before*100:.1f}%)")
    logger.info(f"✅ Symbols preserved: {fixed_symbols_after:,}")
    
    return True

def verify_fixed_database():
    """Verify the fixed database is working correctly."""
    logger.info("=== VERIFYING FIXED DATABASE ===")
    
    db_path = Path("../data/duckdb/ohlcv.db")
    if not db_path.exists():
        logger.error(f"Fixed database not found: {db_path}")
        return False
    
    conn = duckdb.connect(str(db_path))
    
    # Basic verification
    total_records = conn.execute("SELECT COUNT(*) FROM ohlcv").fetchone()[0]
    unique_symbols = conn.execute("SELECT COUNT(DISTINCT symbol) FROM ohlcv").fetchone()[0]
    logger.info(f"Database verification: {total_records:,} records, {unique_symbols:,} symbols")
    
    # Check for duplicates
    duplicates = conn.execute("""
        SELECT 
            symbol,
            COUNT(*) as total_records,
            COUNT(DISTINCT timestamp) as unique_timestamps,
            COUNT(*) - COUNT(DISTINCT timestamp) as duplicate_count
        FROM ohlcv
        GROUP BY symbol
        HAVING COUNT(*) != COUNT(DISTINCT timestamp)
        ORDER BY duplicate_count DESC
        LIMIT 5
    """).fetchdf()
    
    if len(duplicates) > 0:
        logger.error(f"❌ Still found {len(duplicates)} symbols with duplicates")
        for _, row in duplicates.iterrows():
            symbol = row['symbol']
            total = row['total_records']
            unique = row['unique_timestamps']
            dup_count = row['duplicate_count']
            logger.error(f"  {symbol}: {total:,} total, {unique:,} unique, {dup_count:,} duplicates")
        conn.close()
        return False
    else:
        logger.info("✅ No duplicates found in fixed database")
    
    # Test analytical queries
    logger.info("Testing analytical queries...")
    
    # Simple query
    start_time = time.time()
    count = conn.execute("SELECT COUNT(*) FROM ohlcv WHERE symbol = 'AXISBANK'").fetchone()[0]
    query_time = time.time() - start_time
    logger.info(f"✅ Single symbol query: {count:,} records in {query_time:.3f}s")
    
    # Technical indicators
    start_time = time.time()
    tech_query = conn.execute("""
        SELECT 
            timestamp,
            close,
            AVG(close) OVER (ORDER BY timestamp ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) as sma_20,
            AVG(close) OVER (ORDER BY timestamp ROWS BETWEEN 49 PRECEDING AND CURRENT ROW) as sma_50
        FROM ohlcv 
        WHERE symbol = 'AXISBANK'
        ORDER BY timestamp DESC
        LIMIT 5
    """).fetchdf()
    tech_time = time.time() - start_time
    logger.info(f"✅ Technical indicators: {len(tech_query)} records in {tech_time:.3f}s")
    
    # Multi-symbol analysis
    start_time = time.time()
    multi_query = conn.execute("""
        SELECT 
            symbol,
            COUNT(*) as records,
            AVG(volume) as avg_volume,
            STDDEV(close) as volatility
        FROM ohlcv 
        WHERE symbol IN ('AXISBANK', 'ADANIENT', 'CANFINHOME')
        GROUP BY symbol
        ORDER BY symbol
    """).fetchdf()
    multi_time = time.time() - start_time
    logger.info(f"✅ Multi-symbol analysis: {len(multi_query)} symbols in {multi_time:.3f}s")
    
    conn.close()
    
    logger.info("✅ Fixed database verification complete")
    return True

def main():
    """Main function to fix duplicate timestamps and verify the fix."""
    logger.info("=== DATABASE DUPLICATE TIMESTAMP FIX ===")
    
    try:
        # Fix the duplicates
        if fix_duplicate_timestamps():
            # Verify the fix
            if verify_fixed_database():
                logger.info("🎉 DATABASE CLEANING COMPLETE")
                logger.info("✅ All duplicate timestamps removed")
                logger.info("✅ Database ready for production use")
                logger.info("✅ Analytical queries working correctly")
                return 0
            else:
                logger.error("❌ Database verification failed")
                return 1
        else:
            logger.error("❌ Failed to fix duplicate timestamps")
            return 1
            
    except Exception as e:
        logger.error(f"❌ Fix process failed: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return 1

if __name__ == '__main__':
    exit(main())