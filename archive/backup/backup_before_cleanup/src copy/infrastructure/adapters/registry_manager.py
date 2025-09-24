#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Registry Manager - Eliminates Global State
Replaces global registries with dependency injection
"""

from typing import Dict, Any, Optional, Type, List
from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)


class RegistryManager:
    """
    SINGLE RESPONSIBILITY: Manage component registries without global state.
    
    This replaces all global registries with a dependency-injected manager.
    No global variables - everything is explicitly passed.
    """
    
    def __init__(self):
        """Initialize registry manager."""
        self._scanners: Dict[str, Type] = {}
        self._strategies: Dict[str, Type] = {}
        self._risk_managers: Dict[str, Any] = {}
        self._order_managers: Dict[str, Any] = {}
        self._metrics_collectors: Dict[str, Any] = {}
        self._execution_loggers: Dict[str, Any] = {}
        
        logger.info("RegistryManager initialized - no global state")
    
    # Scanner Registry (replaces global scanner registry)
    def register_scanner(self, name: str, scanner_class: Type) -> None:
        """Register a scanner class."""
        if not hasattr(scanner_class, 'scan'):
            raise ValueError(f"Scanner {name} must have 'scan' method")
        
        self._scanners[name] = scanner_class
        logger.info(f"Registered scanner: {name}")
    
    def get_scanner(self, name: str) -> Optional[Type]:
        """Get scanner class by name."""
        return self._scanners.get(name)
    
    def list_scanners(self) -> List[str]:
        """List all registered scanner names."""
        return list(self._scanners.keys())
    
    def create_scanner_instance(self, name: str, **kwargs) -> Optional[Any]:
        """Create scanner instance with parameters."""
        scanner_class = self._scanners.get(name)
        if scanner_class is None:
            logger.error(f"Scanner not found: {name}")
            return None
        
        try:
            return scanner_class(**kwargs)
        except Exception as e:
            logger.error(f"Error creating scanner {name}: {e}")
            return None
    
    # Strategy Registry
    def register_strategy(self, name: str, strategy_class: Type) -> None:
        """Register a strategy class."""
        if not hasattr(strategy_class, 'on_bar'):
            raise ValueError(f"Strategy {name} must have 'on_bar' method")
        
        self._strategies[name] = strategy_class
        logger.info(f"Registered strategy: {name}")
    
    def get_strategy(self, name: str) -> Optional[Type]:
        """Get strategy class by name."""
        return self._strategies.get(name)
    
    def list_strategies(self) -> List[str]:
        """List all registered strategy names."""
        return list(self._strategies.keys())
    
    # Risk Manager Registry (replaces global risk manager)
    def register_risk_manager(self, name: str, risk_manager: Any) -> None:
        """Register a risk manager instance."""
        self._risk_managers[name] = risk_manager
        logger.info(f"Registered risk manager: {name}")
    
    def get_risk_manager(self, name: str = "default") -> Optional[Any]:
        """Get risk manager instance."""
        return self._risk_managers.get(name)
    
    # Order Manager Registry (replaces global order manager)
    def register_order_manager(self, name: str, order_manager: Any) -> None:
        """Register an order manager instance."""
        self._order_managers[name] = order_manager
        logger.info(f"Registered order manager: {name}")
    
    def get_order_manager(self, name: str = "default") -> Optional[Any]:
        """Get order manager instance."""
        return self._order_managers.get(name)
    
    # Metrics Collector Registry (replaces global metrics)
    def register_metrics_collector(self, name: str, collector: Any) -> None:
        """Register a metrics collector instance."""
        self._metrics_collectors[name] = collector
        logger.info(f"Registered metrics collector: {name}")
    
    def get_metrics_collector(self, name: str = "default") -> Optional[Any]:
        """Get metrics collector instance."""
        return self._metrics_collectors.get(name)
    
    # Execution Logger Registry (replaces global logger)
    def register_execution_logger(self, name: str, logger_instance: Any) -> None:
        """Register an execution logger instance."""
        self._execution_loggers[name] = logger_instance
        logger.info(f"Registered execution logger: {name}")
    
    def get_execution_logger(self, name: str = "default") -> Optional[Any]:
        """Get execution logger instance."""
        return self._execution_loggers.get(name)
    
    # Utility methods
    def clear_all(self) -> None:
        """Clear all registries (useful for testing)."""
        self._scanners.clear()
        self._strategies.clear()
        self._risk_managers.clear()
        self._order_managers.clear()
        self._metrics_collectors.clear()
        self._execution_loggers.clear()
        logger.info("All registries cleared")
    
    def get_registry_status(self) -> Dict[str, int]:
        """Get status of all registries."""
        return {
            'scanners': len(self._scanners),
            'strategies': len(self._strategies),
            'risk_managers': len(self._risk_managers),
            'order_managers': len(self._order_managers),
            'metrics_collectors': len(self._metrics_collectors),
            'execution_loggers': len(self._execution_loggers)
        }


# Factory function to create registry manager (replaces global access)
def create_registry_manager() -> RegistryManager:
    """Factory function to create registry manager."""
    return RegistryManager()

