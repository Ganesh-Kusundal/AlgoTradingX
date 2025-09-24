from abc import ABC, abstractmethod
from ...domain.entities.risk.risk_profile import RiskDecision
from ...shared.value_objects.order_draft import OrderDraft

class RiskGuardPort(ABC):
    @abstractmethod
    def authorize(self, order_draft: OrderDraft) -> RiskDecision:
        pass