#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Strategy Serializers

Strategy data serialization
"""

class StrategySerializer:
    @staticmethod
    def serialize(strategy):
        """
        Serialize strategy to dict
        """
        return {
            "strategy_id": str(strategy.strategy_id),
            "name": strategy.name,
            "config": strategy.config,
            "state": strategy.state,
            "created_at": strategy.created_at.isoformat() if hasattr(strategy, 'created_at') else None
        }
        
    @staticmethod
    def deserialize(data):
        """
        Deserialize dict to strategy
        """
        # Implementation here
        pass

class BacktestResultSerializer:
    @staticmethod
    def serialize(results):
        """
        Serialize backtest results to dict
        """
        return {
            "total_return": results.get("total_return", 0),
            "sharpe_ratio": results.get("sharpe_ratio", 0),
            "max_drawdown": results.get("max_drawdown", 0),
            "win_rate": results.get("win_rate", 0),
            "num_trades": results.get("num_trades", 0),
            "trades": results.get("trades", [])
        }