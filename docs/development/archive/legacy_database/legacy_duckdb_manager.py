import duckdb
import pandas as pd
import os
import logging

logger = logging.getLogger(__name__)

_conn = None
_mounted = False
_base_path = "/Users/apple/Downloads/AlgoTrading/data"

def init_db():
    global _conn
    if _conn is None:
        _conn = duckdb.connect(':memory:')
        # Load parquet extension if needed
        try:
            _conn.execute("INSTALL parquet;")
            _conn.execute("LOAD parquet;")
        except:
            pass  # May be automatic in newer versions
        logger.info("DuckDB connection initialized.")
    return _conn

def mount_data(path: str = None, subset_symbols: list = None, create_ohlcv: bool = False):
    global _mounted, _conn
    if _conn is None:
        init_db()
    if path is None:
        path = _base_path
    if not _mounted:
        if not os.path.exists(path):
            raise ValueError(f"Data directory {path} does not exist.")
        
        files = [f for f in os.listdir(path) if f.endswith('_minute.parquet')]
        if subset_symbols:
            files = [f for f in files if f.replace('_minute.parquet', '') in subset_symbols]
        views = []
        for f in files:
            symbol = f.replace('_minute.parquet', '')
            file_path = os.path.join(path, f)
            try:
                _conn.execute(f"CREATE OR REPLACE VIEW \"{symbol}\" AS SELECT * FROM read_parquet('{file_path}');")
                logger.info(f"Created view for {symbol}")
                views.append(symbol)
            except Exception as e:
                logger.error(f"Failed to create view for {symbol}: {e}")
        
        if create_ohlcv and views:
            # Create compatibility ohlcv view with a fixed subset (first 3) for speed.
            # Ensure all SELECTs project the SAME columns in the SAME order.
            fixed_symbols = views[:3]  # Limit to 3 to avoid a massive UNION
            union_parts = []
            for s in fixed_symbols:
                try:
                    # Project a consistent schema. Add the literal symbol column to ensure presence.
                    # Cast to stable types to avoid type mismatches across parquet files.
                    select_stmt = (
                        f"(SELECT '{s}'::VARCHAR AS symbol, "
                        f"CAST(timestamp AS TIMESTAMP) AS timestamp, "
                        f"CAST(open AS DOUBLE) AS open, "
                        f"CAST(high AS DOUBLE) AS high, "
                        f"CAST(low AS DOUBLE) AS low, "
                        f"CAST(close AS DOUBLE) AS close, "
                        f"CAST(volume AS BIGINT) AS volume "
                        f"FROM \"{s}\")"
                    )
                    # Validate projection quickly to catch missing columns per symbol
                    _conn.execute(f"SELECT * FROM {select_stmt} LIMIT 1")
                    union_parts.append(select_stmt)
                except Exception as e:
                    logger.warning(f"Skipping symbol '{s}' for ohlcv view due to schema mismatch: {e}")

            if union_parts:
                ohlcv_sql = " UNION ALL ".join(union_parts)
                _conn.execute(f"CREATE OR REPLACE VIEW ohlcv AS {ohlcv_sql};")
                logger.info("Created compatibility ohlcv view (fixed subset, consistent schema).")
            else:
                logger.warning("No compatible symbols found to create 'ohlcv' view. Skipping view creation.")
        
        _mounted = True
        logger.info("Data mounted successfully.")

def query_data(sql: str) -> pd.DataFrame:
    if not _mounted:
        mount_data()
    conn = init_db()
    try:
        result = conn.execute(sql).fetchdf()
        logger.info(f"Query executed successfully: {sql[:50]}...")
        return result
    except Exception as e:
        logger.error(f"Query failed: {e}")
        raise
