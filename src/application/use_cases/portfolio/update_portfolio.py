#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Update Portfolio Use Case
"""

class UpdatePortfolio:
    def __init__(self, portfolio_repository):
        self.portfolio_repository = portfolio_repository
        
    def execute(self, portfolio):
        """
        Update portfolio in repository
        """
        self.portfolio_repository.save(portfolio)