#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Charts Component

Chart components
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def create_performance_chart(data, title="Performance"):
    """
    Create a performance line chart
    """
    fig = px.line(data, x='Date', y='Value', title=title)
    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Portfolio Value",
        template="plotly_white"
    )
    return fig

def create_pnl_chart(data, title="P&L Distribution"):
    """
    Create a P&L distribution chart
    """
    fig = px.histogram(data, x='P&L', title=title, nbins=20)
    fig.update_layout(
        xaxis_title="Profit/Loss",
        yaxis_title="Frequency",
        template="plotly_white"
    )
    return fig

def create_positions_chart(data, title="Positions"):
    """
    Create a positions pie chart
    """
    fig = px.pie(data, values='Value', names='Symbol', title=title)
    fig.update_layout(template="plotly_white")
    return fig