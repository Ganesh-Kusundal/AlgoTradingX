import sys
sys.path.insert(0, 'src')
from database.clean_db_manager import query_data, get_symbols
import pandas as pd

# Number of symbols
symbols = get_symbols()
print(f"Number of symbols: {len(symbols)}")

# Date range using pandas for parsing
df = query_data("SELECT MIN(CAST(timestamp AS DATE)) as min_date, MAX(CAST(timestamp AS DATE)) as max_date FROM ohlcv")
if not df.empty:
    min_date = pd.to_datetime(df['min_date'].iloc[0])
    max_date = pd.to_datetime(df['max_date'].iloc[0])
    delta = (max_date - min_date).days
    print(f"Date range: {min_date.date()} to {max_date.date()} ({delta} days)")
else:
    print("No data found")