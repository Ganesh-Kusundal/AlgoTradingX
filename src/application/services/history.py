import duckdb
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class StrategyHistory:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = duckdb.connect(db_path)
        self._create_table()

    def _create_table(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS strategy_history (
                id SERIAL PRIMARY KEY,
                strategy VARCHAR,
                symbol VARCHAR,
                metrics JSON,
                run_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

    def log_backtest(self, strategy: str, symbol: str, metrics: Dict[str, Any]):
        # Log backtest metrics to DB

        self.conn.execute(
            "INSERT INTO strategy_history (strategy, symbol, metrics) VALUES (?, ?, ?)",
            (strategy, symbol, metrics)
        )
        self.conn.commit()
        logger.info(f"Logged history for {strategy} on {symbol}")

    def query_history(self, strategy: Optional[str] = None, symbol: Optional[str] = None, limit: int = 100) -> List[Dict[str, Any]]:
        # Query historical metrics (fast <1s)

        query = "SELECT strategy, symbol, metrics, run_date FROM strategy_history"
        params = []
        if strategy:
            query += " WHERE strategy = ?"
            params.append(strategy)
        if symbol:
            query += " AND symbol = ?" if strategy else " WHERE symbol = ?"
            params.append(symbol)
        query += f" ORDER BY run_date DESC LIMIT {limit}"
        results = self.conn.execute(query, params).fetchall()
        history = [{"strategy": r[0], "symbol": r[1], "metrics": r[2], "run_date": r[3]} for r in results]
        logger.info(f"Queried {len(history)} history records")
        return history

    def close(self):
        self.conn.close()