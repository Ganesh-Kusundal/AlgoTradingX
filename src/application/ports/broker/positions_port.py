
from abc import ABC, abstractmethod
from typing import List
from src.domains.portfolio.models.position import Position

class PositionsPort(ABC):
    @abstractmethod
    def get_positions(self) -> List[Position]:
        pass
