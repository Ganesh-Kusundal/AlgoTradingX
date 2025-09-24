#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Streamlit dashboard for AlgoTrading."""

import streamlit as st


def run_dashboard():
    st.set_page_config(page_title="AlgoTrading Dashboard", layout="wide")
    st.title("AlgoTrading Dashboard")

    # Use DatabaseManager from duckdb_data_handler
    from src.infrastructure.database.duckdb_data_handler import get_database_manager
    dm = get_database_manager("trading.db")

    # High-level stats
    c1, c2, c3 = st.columns(3)
    symbols = dm.get_available_symbols()
    dates = dm.get_available_dates()
    
    # Calculate approximate total records (symbols * dates * avg_records_per_day)
    approx_total = len(symbols) * len(dates) * 75  # Estimate 75 records per symbol per day
    
    c1.metric("Estimated Records", f"{approx_total:,}")
    c2.metric("Symbols", len(symbols))
    c3.metric("Latest Date", dates[-1] if dates else "None")

    st.markdown("---")
    st.header("Symbol Viewer")

    symbol = st.selectbox("Select Symbol", symbols)
    limit = st.slider("Bars", min_value=100, max_value=5000, value=500, step=100)

    # Get data using DatabaseManager
    data = dm.get_latest_data(symbol, limit=limit)
    if data and 'data' in data and len(data['data']) > 0:
        # Convert to simple format for chart
        import pandas as pd
        records = data['data']
        df = pd.DataFrame(records)
        if 'timestamp' in df.columns and 'close' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df_chart = df.set_index('timestamp')['close']
            st.line_chart(df_chart, height=300)
        else:
            st.info("Data format not suitable for charting")
    else:
        st.warning("No data available for selected symbol")

    st.caption("Powered by Hive Data and Streamlit")
    return True


def main():
    run_dashboard()


if __name__ == "__main__":
    main()
