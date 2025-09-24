#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Trading Dashboard

Trading dashboard views
"""

import streamlit as st
import pandas as pd
import plotly.express as px

def trading_dashboard():
    """
    Main trading dashboard view
    """
    st.title("Trading Dashboard")
    
    # Portfolio summary
    st.header("Portfolio Summary")
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Value", "₹1,250,000", "+2.5%")
    col2.metric("Today's P&L", "₹25,000", "+1.2%")
    col3.metric("Cash Balance", "₹250,000", "")
    
    # Positions table
    st.header("Open Positions")
    positions_data = pd.DataFrame({
        'Symbol': ['RELIANCE', 'TCS', 'INFY', 'HDFC'],
        'Quantity': [100, 50, 75, 50],
        'Avg Price': [2200.50, 3500.00, 1400.75, 2700.00],
        'Current Price': [2250.00, 3550.00, 1425.00, 2750.00],
        'P&L': [49500, 25000, 18562.5, 25000]
    })
    st.dataframe(positions_data)
    
    # Performance chart
    st.header("Portfolio Performance")
    performance_data = pd.DataFrame({
        'Date': pd.date_range('2023-01-01', periods=30),
        'Value': [1000000 + i*10000 + (i%5)*5000 for i in range(30)]
    })
    fig = px.line(performance_data, x='Date', y='Value', title='Portfolio Value Over Time')
    st.plotly_chart(fig)