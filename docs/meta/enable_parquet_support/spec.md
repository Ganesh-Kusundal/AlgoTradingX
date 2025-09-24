# Feature Specification — Enable Parquet Support for Data Loading

## Problem Statement
The current data loading mechanism in the trading system relies on CSV files, which are slow to read and process for large datasets. Parquet format offers columnar storage, compression, and faster query performance when used with DuckDB.

## Scope
- In Scope:
  - Modify data_loader.py to check for and use Parquet files if available.
  - Add functionality to automatically convert CSV files to Parquet format (one-time per file) if Parquet does not exist.
  - Ensure the Parquet files include the 'symbol' column derived from the filename.
  - Update load_data() to read from Parquet files for date filtering and return DataFrames as before.
  - Test the conversion and loading process.
- Out of Scope:
  - Converting existing DB tables to Parquet (focus on file-based loading).
  - Bulk loading all data into permanent DB tables (keep on-demand loading).
  - Installing new dependencies (use existing pandas and DuckDB; assume pyarrow is available for to_parquet).

## User Personas
- Developer: Needs faster data loading for backtesting and analysis to iterate quickly on trading strategies.

## User Stories
- As a Developer, I want data_loader.py to automatically convert CSV to Parquet on first load, so that subsequent loads are faster without manual intervention.
- As a Developer, I want load_data() to seamlessly use Parquet files when available, so that the existing API remains unchanged and performance improves.

## Acceptance Criteria
- Given a CSV file exists but no Parquet, When load_data() is called, Then Parquet file is created with the same data plus 'symbol' column, and used for loading.
- Given Parquet file exists, When load_data() is called, Then data is read directly from Parquet without conversion.
- Given 372 CSV files, When converting all via a test run, Then all Parquet files are created successfully without errors.
- Given converted Parquet files, When querying via DuckDB (e.g., register and SELECT), Then results match CSV loading and performance is improved (faster read times).

## Constraints
- Performance: Conversion should be one-time; loading from Parquet should be 2-5x faster than CSV for large files.
- Compliance: Maintain data integrity; no loss of timestamp, OHLCV columns.