
from abc import ABC, abstractmethod
from typing import AsyncIterator
from src.domains.trading.models.fill import Fill

class FillsPort(ABC):
    @abstractmethod
    def subscribe_fills(self) -> AsyncIterator[Fill]:
        pass
