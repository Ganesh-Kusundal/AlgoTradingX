
from abc import ABC, abstractmethod
from src.shared.value_objects.order_draft import OrderDraft
from src.shared.value_objects.identifiers import OrderId

class OrdersPort(ABC):
    @abstractmethod
    def place(self, order_draft: OrderDraft) -> OrderId:
        pass

    @abstractmethod
    def cancel(self, order_id: OrderId) -> bool:
        pass
