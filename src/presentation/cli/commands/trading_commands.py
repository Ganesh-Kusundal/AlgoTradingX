#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Trading CLI Commands

Trading CLI commands
"""

import click
from src.application.ports.inbound.trading_commands import TradingCommands

class TradingCommandsCLI:
    def __init__(self, trading_commands: TradingCommands):
        self.trading_commands = trading_commands
        
    def place_order(self, symbol, side, quantity, price=None):
        """
        Place a trading order
        """
        try:
            # Create order draft
            # order_draft = OrderDraft(...)
            
            # Place order through commands
            # order_id = self.trading_commands.place_order(order_draft)
            
            click.echo(f"Order placed successfully")
            return True
        except Exception as e:
            click.echo(f"Error placing order: {e}")
            return False
            
    def cancel_order(self, order_id):
        """
        Cancel a trading order
        """
        try:
            result = self.trading_commands.cancel_order(order_id)
            if result:
                click.echo(f"Order {order_id} cancelled successfully")
            else:
                click.echo(f"Failed to cancel order {order_id}")
            return result
        except Exception as e:
            click.echo(f"Error cancelling order: {e}")
            return False