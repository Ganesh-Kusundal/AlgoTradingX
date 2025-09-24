#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Broker Configuration

Dhan API configuration + credentials
"""

import os

class BrokerConfig:
    def __init__(self):
        self.api_key = os.getenv("DHAN_API_KEY", "")
        self.access_token = os.getenv("DHAN_ACCESS_TOKEN", "")
        self.base_url = "https://api.dhan.co"
        self.enable_paper_trading = os.getenv("PAPER_TRADING", "false").lower() == "true"
        
    def is_live_trading(self):
        """
        Check if live trading is enabled
        """
        return not self.enable_paper_trading
        
    def get_auth_headers(self):
        """
        Get authentication headers for API requests
        """
        return {
            "access-token": self.access_token,
            "Content-Type": "application/json"
        }