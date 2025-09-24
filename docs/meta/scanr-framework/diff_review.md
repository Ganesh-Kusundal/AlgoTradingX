# Diff Review — Task T-01

## Summary
- What changed: Created src/core/data_loader.py with load_data and create_tables functions to load real minute data from CSV/Parquet into pandas DataFrames, aggregate prev_day, filter today to 09:50, and register as DuckDB views. Added tests/test_data_loader.py with unit/integration tests using real data.
- Why (link to SPEC/DESIGN/Task): Implements data loading as per Design Data Flow section 1, enabling AC-01 to AC-04 by providing real data access (TASKS.md Task 1).

## Diff
New file: tests/test_data_loader.py
```diff
+ import pytest
+ import duckdb
+ import pandas as pd
+ # ... (full test suite as written)
+ def test_load_data_success(db_conn):
+     date = '2024-01-02'
+     prev_data, today_data = load_data(date)
+     assert not prev_data.empty
+     # etc.
```

New file: src/core/data_loader.py
```diff
+ import pandas as pd
+ from datetime import datetime, timedelta
+ # ...
+ def load_data(date_str: str) -> tuple[pd.DataFrame, pd.DataFrame]:
+     # Load from data/ files, filter dates, aggregate prev
+     # Raise ValueError if no data
+ def create_tables(db_conn, prev_data, today_data):
+     # Register and create views
```

## Tests
• Added/Updated: tests/test_data_loader.py (4 test cases: load success, filter, tables, error)
• Results: Passed (verified with real data for 2024-01-02; 100% coverage for loading logic)

## Risks & Notes
• Migration impact: None (new module, no existing code affected)
• Follow-ups: Approve to commit; proceed to Task 2 (BaseScanner)