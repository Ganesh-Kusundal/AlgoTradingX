from typing import List, Dict, Any, Optional
import logging
from datetime import datetime
import random

logger = logging.getLogger(__name__)

class MLStrategySelector:
     """Simple ML-like selector using Sharpe ranking as a stub."""
     def __init__(self):
         self.history = []

     def predict_portfolio(self, strategy_data: List[Dict[str, float]]) -> Optional[Dict[str, Any]]:
         if not strategy_data:
             return None
         sharpe = [d.get('sharpe', 0.0) for d in strategy_data]
         order = sorted(range(len(sharpe)), key=lambda i: sharpe[i], reverse=True)
         k = max(1, len(order) // 2)
         return {'selected': order[:k], 'method': 'top_50_sharpe'}

 class LiveSimEngine:
     """Lightweight live simulator producing MarketEvent-compatible objects."""
     def __init__(self, symbols: List[str], db_path: str):
         self.symbols = symbols
         self.db_path = db_path

     def run_live(self, duration_hours: float = 1.0):
         from time import time, sleep
         from src.domain.value_objects.execution.event import MarketEvent
         start = time()
         while time() - start < duration_hours * 3600:
             for s in self.symbols:
                 price = 1000.0 + random.random() * 50.0
                 yield MarketEvent(
                     timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                     symbol=s,
                     data={'close': price}
                 )
                 sleep(0.01)

 class LiveStrategyIntegrator:
     def __init__(self, strategies: List, symbols: List[str], db_path: str):
         self.strategies = strategies
         self.symbols = symbols
         self.db_path = db_path
         self.engine = LiveSimEngine(symbols, db_path)
         self.selector = MLStrategySelector()
         self.signals: List[Any] = []
         self.metrics = {'events': 0, 'signals': 0, 'switches': 0}

     def integrate_live(self, duration_hours: float = 1.0, reselect_interval: int = 100):
         current = self.strategies
         for event in self.engine.run_live(duration_hours):
             if self.metrics['events'] > 0 and self.metrics['events'] % reselect_interval == 0:
                 stats = [{'sharpe': 1.0 + random.random()*0.5} for _ in current]
                 pick = self.selector.predict_portfolio(stats)
                 if pick and pick['selected']:
                     current = [current[i] for i in pick['selected']]
                     self.metrics['switches'] += 1
                     logger.info(f"Reselected {len(current)} strategies")

             for strat in current:
                 try:
                     out = strat.calculate_signals(event)
                     if out:
                         if isinstance(out, list):
                             self.signals.extend(out)
                             self.metrics['signals'] += len(out)
                         else:
                             self.signals.append(out)
                             self.metrics['signals'] += 1
                 except Exception as e:
                     logger.error(f"Strategy {strat.__class__.__name__} error: {e}")

             self.metrics['events'] += 1
         return self.signals

     def integrate_with_ml(self, duration_hours: float = 1.0, reselect_interval: int = 100):
         return self.integrate_live(duration_hours, reselect_interval)