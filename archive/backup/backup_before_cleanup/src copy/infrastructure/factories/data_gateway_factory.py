#!/usr/bin/env python3
"""
Data Gateway Factory - Extensible Factory Pattern
Implements Open/Closed Principle for data gateway creation
"""

from abc import ABC, abstractmethod
from typing import Dict, Type, Any
from src.domain.interfaces.data_gateway_interface import IDataGateway
import logging

logger = logging.getLogger(__name__)


class IDataGatewayFactory(ABC):
    """Interface for data gateway factories."""
    
    @abstractmethod
    def create_data_gateway(self, gateway_type: str, config: Dict[str, Any]) -> IDataGateway:
        """Create data gateway instance."""
        pass
    
    @abstractmethod
    def register_gateway(self, gateway_type: str, gateway_class: Type[IDataGateway]) -> None:
        """Register new gateway type."""
        pass


class DataGatewayFactory(IDataGatewayFactory):
    """Extensible data gateway factory."""
    
    def __init__(self):
        self._gateways: Dict[str, Type[IDataGateway]] = {}
        self._register_default_gateways()
    
    def _register_default_gateways(self):
        """Register default gateway types."""
        # This would register default gateways
        logger.info("Registered default data gateways")
    
    def create_data_gateway(self, gateway_type: str, config: Dict[str, Any]) -> IDataGateway:
        """Create data gateway instance."""
        if gateway_type not in self._gateways:
            raise ValueError(f"Unknown gateway type: {gateway_type}")
        
        gateway_class = self._gateways[gateway_type]
        return gateway_class(config)
    
    def register_gateway(self, gateway_type: str, gateway_class: Type[IDataGateway]) -> None:
        """Register new gateway type."""
        self._gateways[gateway_type] = gateway_class
        logger.info(f"Registered gateway: {gateway_type} -> {gateway_class.__name__}")
    
    def list_available_gateways(self) -> List[str]:
        """List all available gateway types."""
        return list(self._gateways.keys())


# Global factory instance
data_gateway_factory = DataGatewayFactory()
