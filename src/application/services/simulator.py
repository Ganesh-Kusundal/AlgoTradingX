import pandas as pd
from src.infrastructure.database.duckdb_data_handler import get_database_manager

class TradeSimulator:
    def __init__(self):
        pass
    
    def fetch_historical_data(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        Fetch historical minute data for a symbol between dates.
        """
        sql = f"""
        SELECT *
        FROM "{symbol}"
        WHERE timestamp >= '{start_date}' AND timestamp <= '{end_date}'
        ORDER BY timestamp
        """
        db_manager = get_database_manager()
        return db_manager.execute_custom_query(sql)
    
    def simulate_trade(self, symbol: str, entry_price: float, quantity: int, side: str = 'buy') -> dict:
        """
        Simulate a trade execution.
        """
        # Get latest price
        latest = get_database_manager().execute_custom_query(f'SELECT close FROM "{symbol}" ORDER BY timestamp DESC LIMIT 1')
        if latest.empty:
            return {'error': 'No data'}
        
        exec_price = latest['close'].iloc[0]
        pnl = (exec_price - entry_price) * quantity if side == 'buy' else (entry_price - exec_price) * quantity
        return {'symbol': symbol, 'exec_price': exec_price, 'pnl': pnl, 'side': side}
