#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Handle Breach Use Case
"""

class HandleBreach:
    def __init__(self, breach_handler):
        self.breach_handler = breach_handler
        
    def execute(self, breach_details):
        """
        Handle risk limit breach
        """
        self.breach_handler.handle_breach(breach_details)