import abc
import numpy as np
import logging

logger = logging.getLogger(__name__)

class RiskManager(abc.ABC):
    def __init__(self, portfolio_value: float, max_risk_pct: float = 0.05):
        self.portfolio_value = portfolio_value
        self.max_risk_pct = max_risk_pct

    @abc.abstractmethod
    def size_position(self, signal: 'SignalEvent', expected_var: float) -> float:
        """Calculate position size based on risk."""
        pass

class HistoricalVaRCalculator(RiskManager):
    def __init__(self, confidence: float = 0.95, **kwargs):
        super().__init__(**kwargs)
        self.confidence = confidence

    def calculate_var(self, returns: np.ndarray) -> float:
        """Historical VaR: percentile of losses."""

        if len(returns) == 0:
            logger.warning("No returns for VaR calc")
            return 0.0
        sorted_returns = np.sort(returns)
        var_idx = int((1 - self.confidence) * len(sorted_returns))
        var = -sorted_returns[var_idx]  # Positive loss
        logger.info(f"VaR {self.confidence*100}%: {var:.4f}")
        return var

    def size_position(self, signal: 'SignalEvent', expected_var: float) -> float:
        if expected_var > self.max_risk_pct:
            logger.error(f"Expected VaR {expected_var} exceeds max {self.max_risk_pct}")
            raise ValueError("Risk limit exceeded")
        risk_budget = self.portfolio_value * self.max_risk_pct
        size = risk_budget / expected_var  # Simplified Kelly/VaR sizing
        logger.info(f"Sized position for {signal.symbol}: {size}")
        return size