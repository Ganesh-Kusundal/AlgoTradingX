from dataclasses import dataclass, field
from src.shared.value_objects.identifiers import AccountId
from src.shared.value_objects.money import Money

@dataclass
class Entity:
    pass

@dataclass
class Account(Entity):
    account_id: AccountId
    cash_balance: Money = field(default_factory=lambda: Money(amount=100000))
    margin_balance: Money = field(default_factory=Money.zero)
    margin_used: Money = field(default_factory=Money.zero)
    
    def add_cash(self, amount: Money):
        """Add cash to account"""
        self.cash_balance += amount
        
    def remove_cash(self, amount: Money):
        """Remove cash from account"""
        self.cash_balance -= amount
        
    def available_margin(self) -> Money:
        """Calculate available margin"""
        return Money(amount=self.margin_balance.amount - self.margin_used.amount)