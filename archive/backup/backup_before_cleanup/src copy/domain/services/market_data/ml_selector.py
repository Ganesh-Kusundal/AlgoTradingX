from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import numpy as np
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

class MLStrategySelector:
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.is_trained = False

    def train(self, X: np.ndarray, y: np.ndarray):
        # Train on features (sharpe, vol, drawdown) to predict good strategy (Sharpe>1)

        if len(X) < 10:
            logger.warning("Limited data for training; using rule-based fallback")
            return
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
        self.model.fit(X_train, y_train)
        accuracy = self.model.score(X_test, y_test)
        logger.info(f"ML model trained, accuracy: {accuracy:.2f}")
        if accuracy < 0.8:
            logger.warning("Low accuracy; fallback to rules")
        self.is_trained = True

    def select_top_strategies(self, new_features: np.ndarray, n_top: int = 3) -> List[int]:
        # Select top strategies by predicted probability. Fallback to rules if untrained.

        if not self.is_trained or new_features.shape[0] == 0:
            # Rule-based: rank by sharpe
            indices = np.argsort(new_features[:, 0])[::-1][:n_top]  # Desc sharpe
            logger.info("Used rule-based selection")
            return indices.tolist()
        
        probs = self.model.predict_proba(new_features)[:, 1]  # Prob good
        top_indices = np.argsort(probs)[::-1][:n_top]
        logger.info(f"ML selected top {n_top} strategies")
        return top_indices.tolist()

    def predict_portfolio(self, strategies: List[Dict[str, Any]]) -> Dict[str, Any]:
        # Predict for multiple strategies; return diversified top.

        if not strategies:
            return {}
        X = np.array([[s['sharpe'], s.get('vol', 0.05), s.get('drawdown', 0)] for s in strategies])
        y = np.array([1 if s['sharpe'] > 1.0 else 0 for s in strategies])  # For training if needed
        self.train(X, y)  # Incremental
        indices = self.select_top_strategies(X, n_top=3)
        top_strats = [strategies[i] for i in indices]
        portfolio = {'selected': top_strats, 'expected_sharpe': np.mean([s['sharpe'] for s in top_strats])}
        logger.info(f"Portfolio: {len(top_strats)} strategies, avg Sharpe {portfolio['expected_sharpe']:.2f}")
        return portfolio