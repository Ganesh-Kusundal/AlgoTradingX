
from .....domains.trading.models.fill_policy import FillPolicy

class LiveExecutor:
    def __init__(self, policy: FillPolicy):
        self.policy = policy
