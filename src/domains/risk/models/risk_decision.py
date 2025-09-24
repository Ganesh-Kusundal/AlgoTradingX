from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class ValueObject:
    pass

@dataclass(frozen=True)
class RiskDecision(ValueObject):
    is_approved: bool
    approval_id: Optional[str]  # For tracking approved orders
    rejection_reason: Optional[str]
    rule_violated: Optional[str]
    
    @classmethod
    def approved(cls, approval_id: str) -> "RiskDecision":
        return cls(True, approval_id, None, None)
    
    @classmethod  
    def rejected(cls, reason: str, rule: str) -> "RiskDecision":
        return cls(False, None, reason, rule)