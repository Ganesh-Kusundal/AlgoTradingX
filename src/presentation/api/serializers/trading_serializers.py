#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Trading Serializers

Trading data serialization
"""

class OrderSerializer:
    @staticmethod
    def serialize(order):
        """
        Serialize order to dict
        """
        return {
            "order_id": str(order.order_id),
            "symbol_id": str(order.symbol_id),
            "side": order.side.value,
            "quantity": float(order.quantity.value),
            "price": float(order.price.value) if order.price else None,
            "order_type": order.order_type.value,
            "state": order.state.value,
            "filled_quantity": float(order.filled_quantity.value),
            "average_fill_price": float(order.average_fill_price.value) if order.average_fill_price else None
        }
        
    @staticmethod
    def deserialize(data):
        """
        Deserialize dict to order
        """
        # Implementation here
        pass

class PositionSerializer:
    @staticmethod
    def serialize(position):
        """
        Serialize position to dict
        """
        return {
            "symbol_id": str(position.symbol_id),
            "quantity": float(position.quantity.value),
            "average_price": float(position.average_price.value),
            "realized_pnl": float(position.realized_pnl.amount)
        }
        
    @staticmethod
    def deserialize(data):
        """
        Deserialize dict to position
        """
        # Implementation here
        pass