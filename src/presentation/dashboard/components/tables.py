#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tables Component

Table components
"""

import streamlit as st
import pandas as pd

def create_positions_table(data):
    """
    Create a positions table
    """
    st.dataframe(data, use_container_width=True)
    
def create_trades_table(data):
    """
    Create a trades table
    """
    st.dataframe(data, use_container_width=True)
    
def create_metrics_table(data):
    """
    Create a metrics table
    """
    st.dataframe(data, use_container_width=True)

def format_currency(value):
    """
    Format value as currency
    """
    return f"₹{value:,.2f}"
    
def format_percentage(value):
    """
    Format value as percentage
    """
    return f"{value:.2f}%"