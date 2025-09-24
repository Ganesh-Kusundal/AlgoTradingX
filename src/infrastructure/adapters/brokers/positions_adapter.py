#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Positions Adapter

PositionsPort impl with reconciliation
"""

from src.domains.trading.interfaces.positions_port import PositionsPort
from src.domains.portfolio.models.position import Position

class PositionsAdapter(PositionsPort):
    def __init__(self, broker_api=None):
        self.broker_api = broker_api
        
    def get_positions(self):
        """
        Get positions from broker
        """
        if self.broker_api:
            position_data = self.broker_api.get_positions()
            positions = []
            for data in position_data:
                position = Position(**data)
                positions.append(position)
            return positions
        else:
            # Return simulated positions
            return []
            
    def get_position_for_symbol(self, symbol_id):
        """
        Get position for specific symbol
        """
        if self.broker_api:
            position_data = self.broker_api.get_position_for_symbol(symbol_id)
            if position_data:
                return Position(**position_data)
        return None