#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Trading engine with integrated risk management.
"""

import logging
from typing import List, Dict, Any, Type
from datetime import datetime
import time

# Core imports
from src.application.ports.market_data_port import MarketDataPort
from src.application.ports.broker_port import BrokerPort
from src.application.ports.storage_port import StoragePort

# Domain imports
from src.domain.value_objects import TradingSymbol, Timestamp, Money
from src.domain.entities.trading.order import Order, OrderType, Side

# Strategy imports
from src.domain.services.trading.strategy import Strategy

# Risk management
from src.domain.services.risk.risk.risk_management import get_risk_manager, get_order_manager

# Observability
from src.infrastructure.adapters.observability import get_logger, get_metrics_collector, get_execution_logger

logger = get_logger(__name__)
metrics = get_metrics_collector()
execution_logger = get_execution_logger()


class TradingEngine:
    """Main trading engine with integrated risk management."""
    
    def __init__(
        self,
        market_data_port: MarketDataPort,
        broker_port: BrokerPort,
        storage_port: StoragePort,
        config: Dict[str, Any] = None
    ):
        """
        Initialize trading engine.
        
        Args:
            market_data_port: Market data port
            broker_port: Broker port
            storage_port: Storage port
            config: Configuration dictionary
        """
        self.market_data_port = market_data_port
        self.broker_port = broker_port
        self.storage_port = storage_port
        self.config = config or {}
        
        # Initialize risk management
        risk_config = self.config.get('risk', {})
        self.risk_manager = get_risk_manager(risk_config)
        self.order_manager = get_order_manager()
        
        # Engine state
        self.is_running = False
        self.portfolio_value = self.config.get('initial_capital', 100000.0)
        self.positions = {}
        
    def run_backtest(
        self,
        symbols: List[TradingSymbol],
        start_date: Timestamp,
        end_date: Timestamp,
        strategy_class: Type[Strategy],
        initial_capital: float = 100000.0
    ) -> Dict[str, Any]:
        """
        Run backtest with the specified parameters.
        
        Args:
            symbols: List of symbols to trade
            start_date: Start date for backtest
            end_date: End date for backtest
            strategy_class: Strategy class to use
            initial_capital: Initial capital for backtest
            
        Returns:
            Dictionary with backtest results
        """
        start_time = time.time()
        logger.info("Starting backtest", 
                   symbols=[str(s) for s in symbols],
                   start_date=start_date.to_datetime().isoformat(),
                   end_date=end_date.to_datetime().isoformat())
        
        try:
            # Initialize strategy
            strategy = strategy_class(
                data_handler=self.market_data_port,
                events_queue=None  # Not used in this simplified version
            )
            
            # Get historical data
            market_data = self.market_data_port.get_historical_data(
                symbols, start_date, end_date
            )
            
            # Initialize results tracking
            trades_executed = 0
            total_pnl = 0.0
            
            # Main backtest loop (simplified)
            for symbol in symbols:
                if symbol in market_data:
                    # Process data for each symbol
                    symbol_data = market_data[symbol]
                    logger.info(f"Processing {len(symbol_data)} data points for {symbol}")
                    
                    # In a real backtest, you'd iterate through the data chronologically
                    # and process signals and orders
                    
            # Calculate final results
            execution_time = time.time() - start_time
            
            results = {
                "mode": "backtest",
                "symbols": [str(s) for s in symbols],
                "start_date": start_date.to_datetime().isoformat(),
                "end_date": end_date.to_datetime().isoformat(),
                "initial_capital": initial_capital,
                "portfolio_value": self.portfolio_value,
                "total_return": (self.portfolio_value - initial_capital) / initial_capital,
                "trades_executed": trades_executed,
                "total_pnl": total_pnl,
                "sharpe_ratio": 0.0,  # Would need calculation
                "max_drawdown": 0.0,  # Would need calculation
                "processing_time": execution_time,
                "risk_report": self.risk_manager.get_risk_report()
            }
            
            logger.info("Backtest completed", 
                       execution_time=execution_time,
                       trades_executed=trades_executed)
            
            # Record metrics
            metrics.record_latency("backtest", execution_time)
            metrics.record_gauge("portfolio_value", self.portfolio_value)
            
            return results
            
        except Exception as e:
            logger.error("Backtest failed", exception=str(e))
            raise
            
    def run_live_trading(
        self,
        symbols: List[TradingSymbol],
        strategy_class: Type[Strategy],
        initial_capital: float = 100000.0
    ) -> Dict[str, Any]:
        """
        Run live trading session.
        
        Args:
            symbols: List of symbols to trade
            strategy_class: Strategy class to use
            initial_capital: Initial capital for trading
            
        Returns:
            Dictionary with trading results
        """
        start_time = time.time()
        logger.info("Starting live trading session", 
                   symbols=[str(s) for s in symbols])
        
        try:
            # Check if kill switch is active
            if self.risk_manager.kill_switch.is_active():
                raise RuntimeError("Kill switch is active. Cannot start trading.")
            
            # Initialize strategy
            strategy = strategy_class(
                data_handler=self.market_data_port,
                events_queue=None
            )
            
            # Get account info
            account_info = self.broker_port.get_account_info()
            self.portfolio_value = account_info.get('equity', initial_capital)
            
            # Main trading loop (simplified)
            self.is_running = True
            while self.is_running and not self.risk_manager.kill_switch.is_active():
                # Check risk limits
                if not self.risk_manager.check_portfolio_risk(self.portfolio_value, self.positions):
                    logger.warning("Portfolio risk limits exceeded, stopping trading")
                    break
                
                # Get latest market data
                market_data = self.market_data_port.get_latest_data(symbols, limit=10)
                
                # Process each symbol
                for symbol in symbols:
                    if symbol in market_data and market_data[symbol]:
                        # In a real system, you'd process signals and place orders here
                        
                        # Example of checking order risk before submission
                        # This is just a placeholder to demonstrate the concept
                        pass
                
                # Sleep to avoid excessive CPU usage
                time.sleep(1)
                
            # Calculate final results
            execution_time = time.time() - start_time
            
            results = {
                "mode": "live",
                "symbols": [str(s) for s in symbols],
                "initial_capital": initial_capital,
                "portfolio_value": self.portfolio_value,
                "total_return": (self.portfolio_value - initial_capital) / initial_capital,
                "trades_executed": 0,  # Would be tracked in real implementation
                "processing_time": execution_time,
                "risk_report": self.risk_manager.get_risk_report()
            }
            
            logger.info("Live trading session completed", 
                       execution_time=execution_time)
            
            return results
            
        except Exception as e:
            logger.error("Live trading failed", exception=str(e))
            raise
        finally:
            self.is_running = False
            
    def submit_order(self, order: Order) -> str:
        """
        Submit an order with risk checks.
        
        Args:
            order: Order to submit
            
        Returns:
            Order ID
        """
        # Check if order has already been processed (idempotency)
        if self.order_manager.is_order_processed(order.order_id):
            logger.warning("Order already processed", order_id=order.order_id)
            return order.order_id
            
        # Check order risk
        if not self.risk_manager.check_order_risk(order, self.portfolio_value):
            logger.warning("Order rejected by risk management", order_id=order.order_id)
            return None
            
        try:
            # Submit order to broker
            order_id = self.broker_port.submit_order(order)
            
            # Mark order as processed
            self.order_manager.mark_order_processed(order_id)
            
            # Log execution
            execution_logger.log_order_submission(
                order_id=order_id,
                symbol=str(order.symbol),
                quantity=float(order.quantity.amount),
                price=0.0  # Market order, price unknown at submission
            )
            
            logger.info("Order submitted successfully", order_id=order_id)
            metrics.record_counter("orders_submitted", 1)
            
            return order_id
            
        except Exception as e:
            logger.error("Order submission failed", 
                        order_id=order.order_id, 
                        exception=str(e))
            metrics.record_counter("orders_failed", 1)
            raise
            
    def stop(self):
        """Stop the trading engine."""
        self.is_running = False
        logger.info("Trading engine stopped")
        
    def trigger_kill_switch(self, reason: str):
        """
        Trigger the kill switch.
        
        Args:
            reason: Reason for triggering kill switch
        """
        self.risk_manager.kill_switch.trigger(reason)
        self.stop()
        logger.error("Kill switch triggered", reason=reason)