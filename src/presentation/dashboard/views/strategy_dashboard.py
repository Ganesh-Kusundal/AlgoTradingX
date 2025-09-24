#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Strategy Dashboard

Strategy dashboard views
"""

import streamlit as st
import pandas as pd
import plotly.express as px

def strategy_dashboard():
    """
    Strategy dashboard view
    """
    st.title("Strategy Dashboard")
    
    # Strategy selector
    strategies = ['Mean Reversion', 'RSI Strategy', 'MACD Strategy']
    selected_strategy = st.selectbox('Select Strategy', strategies)
    
    # Strategy performance
    st.header(f"Performance: {selected_strategy}")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Return", "15.2%", "+2.1%")
    col2.metric("Sharpe Ratio", "1.8", "+0.2")
    col3.metric("Win Rate", "68%", "+5%")
    col4.metric("Trades", "124", "")
    
    # Recent trades
    st.header("Recent Trades")
    trades_data = pd.DataFrame({
        'Date': pd.date_range('2023-01-01', periods=10),
        'Symbol': ['RELIANCE', 'TCS', 'INFY', 'HDFC', 'ICICI', 'KOTAK', 'SBIN', 'BAJFIN', 'MARUTI', 'LT'],
        'Side': ['BUY', 'SELL', 'BUY', 'SELL', 'BUY', 'SELL', 'BUY', 'SELL', 'BUY', 'SELL'],
        'Quantity': [10, 5, 15, 8, 12, 6, 9, 7, 11, 4],
        'Price': [2200, 3500, 1400, 2700, 800, 1800, 500, 7000, 9000, 1500],
        'P&L': [5000, 2500, 3750, 4000, 1200, 1800, 900, 3500, 1100, 600]
    })
    st.dataframe(trades_data)
    
    # Strategy parameters
    st.header("Strategy Parameters")
    st.slider('RSI Period', 2, 30, 14)
    st.slider('RSI Overbought', 50, 90, 70)
    st.slider('RSI Oversold', 10, 50, 30)
    if st.button('Update Parameters'):
        st.success('Parameters updated successfully!')