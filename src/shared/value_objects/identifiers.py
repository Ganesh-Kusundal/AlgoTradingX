import uuid
from dataclasses import dataclass

@dataclass(frozen=True)
class OrderId:
    value: uuid.UUID

@dataclass(frozen=True)
class FillId:
    value: uuid.UUID

@dataclass(frozen=True)
class PortfolioId:
    value: uuid.UUID

@dataclass(frozen=True)
class AccountId:
    value: uuid.UUID

@dataclass(frozen=True)
class SymbolId:
    value: uuid.UUID

@dataclass(frozen=True)
class StrategyId:
    value: uuid.UUID

@dataclass(frozen=True)
class SignalId:
    value: uuid.UUID

    @classmethod
    def generate(cls):
        return cls(uuid.uuid4())

@dataclass(frozen=True)
class RiskProfileId:
    value: uuid.UUID