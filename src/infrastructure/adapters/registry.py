#!/usr/bin/env python3
"""Registry pattern for strategies and scanners."""

from typing import Any

from .contracts import StrategyConfig, scanner_registry, strategy_registry


class StrategyFactory:
    """Factory for creating strategy instances."""

    @staticmethod
    def create_strategy(name: str, config: StrategyConfig | None = None) -> Any:
        """Create a strategy instance by name.

        Args:
            name: Strategy name
            config: Optional strategy configuration

        Returns:
            Strategy instance

        Raises:
            ValueError: If strategy is not found
        """
        return strategy_registry.create_strategy(name, config)

    @staticmethod
    def get_available_strategies() -> list[str]:
        """Get list of available strategy names.

        Returns:
            List of strategy names
        """
        return strategy_registry.list_strategies()

    @staticmethod
    def get_strategy_config(name: str) -> StrategyConfig:
        """Get default configuration for a strategy.

        Args:
            name: Strategy name

        Returns:
            Strategy configuration
        """
        return strategy_registry.get_config(name)


class ScannerFactory:
    """Factory for creating scanner instances."""

    @staticmethod
    def create_scanner(name: str, config: dict[str, Any] | None = None) -> Any:
        """Create a scanner instance by name.

        Args:
            name: Scanner name
            config: Optional scanner configuration

        Returns:
            Scanner instance

        Raises:
            ValueError: If scanner is not found
        """
        return scanner_registry.create_scanner(name, config)

    @staticmethod
    def get_available_scanners() -> list[str]:
        """Get list of available scanner names.

        Returns:
            List of scanner names
        """
        return scanner_registry.list_scanners()

    @staticmethod
    def get_scanner_config(name: str) -> dict[str, Any]:
        """Get default configuration for a scanner.

        Args:
            name: Scanner name

        Returns:
            Scanner configuration
        """
        return scanner_registry.get_config(name)


# Plugin registration functions
def register_plugin_strategy(name: str, strategy_class: type, config: StrategyConfig) -> None:
    """Register a custom strategy plugin.

    Args:
        name: Strategy name for discovery
        strategy_class: Strategy class implementation
        config: Default configuration
    """
    strategy_registry.register(name, strategy_class, config)


def register_plugin_scanner(name: str, scanner_class: type, config: dict[str, Any]) -> None:
    """Register a custom scanner plugin.

    Args:
        name: Scanner name for discovery
        scanner_class: Scanner class implementation
        config: Default configuration
    """
    scanner_registry.register(name, scanner_class, config)


# Convenience functions for common operations
def create_strategy_from_config(strategy_config: dict[str, Any]) -> Any:
    """Create a strategy from configuration dictionary.

    Args:
        strategy_config: Configuration dictionary with 'name' and 'params' keys

    Returns:
        Strategy instance
    """
    name = strategy_config.get('name')
    if not name:
        raise ValueError("Strategy configuration must include 'name'")

    params = strategy_config.get('params', {})

    config = StrategyConfig(
        name=name,
        parameters=params
    )

    return StrategyFactory.create_strategy(name, config)


def create_scanner_from_config(scanner_config: dict[str, Any]) -> Any:
    """Create a scanner from configuration dictionary.

    Args:
        scanner_config: Configuration dictionary with 'name' and 'params' keys

    Returns:
        Scanner instance
    """
    name = scanner_config.get('name')
    if not name:
        raise ValueError("Scanner configuration must include 'name'")

    params = scanner_config.get('params', {})

    return ScannerFactory.create_scanner(name, params)


# Validation functions
def validate_strategy_config(strategy_name: str, config: StrategyConfig) -> bool:
    """Validate strategy configuration.

    Args:
        strategy_name: Strategy name
        config: Strategy configuration

    Returns:
        True if configuration is valid
    """
    try:
        # Try to create the strategy to validate config
        StrategyFactory.create_strategy(strategy_name, config)
        return True
    except Exception:
        return False


def validate_scanner_config(scanner_name: str, config: dict[str, Any]) -> bool:
    """Validate scanner configuration.

    Args:
        scanner_name: Scanner name
        config: Scanner configuration

    Returns:
        True if configuration is valid
    """
    try:
        # Try to create the scanner to validate config
        ScannerFactory.create_scanner(scanner_name, config)
        return True
    except Exception:
        return False
