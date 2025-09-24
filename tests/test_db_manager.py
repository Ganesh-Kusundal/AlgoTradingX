import pytest
import pandas as pd
import os
import sys

sys.path.insert(0, '.')

def test_single_instance():
    """Verify get_db_connection returns the same instance."""
    from src.core import db_manager
    conn1 = db_manager.get_db_connection()
    conn2 = db_manager.get_db_connection()
    assert id(conn1) == id(conn2)

def test_insert_and_query_real_data():
    """Insert real data from CSV and query back using execute_query."""
    from src.core import db_manager
    csv_path = 'data/3MINDIA_minute.csv'
    if not os.path.exists(csv_path):
        pytest.skip("CSV file not found; ensure real data present")
    df = pd.read_csv(csv_path, nrows=1)
    expected_close = float(df['close'].iloc[0])
    conn = db_manager.get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS stocks (
            symbol VARCHAR,
            timestamp TIMESTAMP,
            open DOUBLE,
            high DOUBLE,
            low DOUBLE,
            close DOUBLE,
            volume BIGINT
        )
    """)
    # Convert to native Python types
    date_str = str(df['date'].iloc[0])
    open_val = float(df['open'].iloc[0])
    high_val = float(df['high'].iloc[0])
    low_val = float(df['low'].iloc[0])
    close_val = float(df['close'].iloc[0])
    volume_int = int(df['volume'].iloc[0])
    row = ['3MINDIA', date_str, open_val, high_val, low_val, close_val, volume_int]
    conn.execute(
        "INSERT INTO stocks (symbol, timestamp, open, high, low, close, volume) VALUES (?, ?, ?, ?, ?, ?, ?)",
        row
    )
    result = conn.execute("SELECT * FROM stocks WHERE symbol = '3MINDIA' LIMIT 1").fetchdf()
    assert len(result) == 1
    assert result['close'][0] == expected_close
    conn.execute("DELETE FROM stocks WHERE symbol = '3MINDIA'")