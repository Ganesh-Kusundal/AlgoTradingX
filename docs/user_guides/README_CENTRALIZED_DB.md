# Centralized Database Framework

## Overview

The centralized database framework provides a single, unified interface for all DuckDB operations in the algorithmic trading system. It exclusively references the data folder and removes all other database references to avoid confusion and maintain integrity.

## Key Features

1. **Single Point of Access**: All database operations go through one centralized manager
2. **Data Folder Exclusive**: Only references the `data` folder for all operations
3. **Improved Integrity**: Eliminates confusion from multiple database references
4. **Simplified Interface**: Easy-to-use methods for common database operations
5. **Performance Optimized**: Uses views for efficient querying without loading all data into memory

## Architecture

The framework consists of:

1. **CentralizedDBManager**: Main class for all database operations
2. **Parquet Mounting**: Efficiently mounts parquet files as views
3. **Query Interface**: Simplified querying with pandas DataFrame results
4. **Data Quality Tools**: Built-in methods for data analysis and reporting

## Usage Examples

### Basic Usage

```python
from src.database.centralized_db import CentralizedDBManager

# Initialize the database manager
with CentralizedDBManager() as db:
    # Mount all parquet data
    db.mount_parquet_data()
    
    # Get list of symbols
    symbols = db.get_symbols()
    print(f"Found {len(symbols)} symbols")
    
    # Query data
    if symbols:
        result = db.query(f"SELECT * FROM '{symbols[0]}' LIMIT 10")
        print(result)
```

### Simple Functions

```python
from src.database.centralized_db import get_symbol_count, get_symbol_list

# Get symbol information without managing connections
symbol_count = get_symbol_count()
symbol_list = get_symbol_list()
```

## File Structure

```
src/database/
├── centralized_db.py          # Main centralized database framework
└── __init__.py               # Package initialization

tests/database/
├── test_centralized_db.py    # Unit tests for the framework

examples/
├── example_centralized_db.py # Example usage
└── demo_centralized_db.py    # Demonstration script
```

## Benefits Over Previous Approach

1. **Eliminates Confusion**: No more multiple database files or references
2. **Maintains Integrity**: Single source of truth for data access
3. **Simplified Maintenance**: One file to update instead of multiple
4. **Better Performance**: Views instead of loading all data into memory
5. **Easier Testing**: Centralized interface makes testing more straightforward

## Migration from Old System

To migrate from the old database system:

1. Replace imports of `db_manager` with `centralized_db`
2. Use `CentralizedDBManager` instead of `UnifiedDBManager`
3. All parquet data operations now reference the `data` folder exclusively

## API Reference

### CentralizedDBManager

#### `__init__(self, data_dir: str = 'data', db_name: str = 'trading_data.db')`
Initialize the database manager.

#### `connect(self)`
Establish connection to DuckDB.

#### `mount_parquet_data(self)`
Mount all parquet files from the data directory as views.

#### `query(self, sql: str, params: Optional[List] = None) -> pd.DataFrame`
Execute a SQL query and return results as a DataFrame.

#### `get_symbols(self) -> List[str]`
Get list of all available symbols.

#### `get_symbol_info(self) -> pd.DataFrame`
Get detailed information about all symbols.

#### `get_data_quality_report(self) -> Dict[str, Any]`
Generate a data quality report.

### Convenience Functions

#### `get_db_manager(data_dir: str = 'data', db_name: str = 'trading_data.db') -> CentralizedDBManager`
Get a CentralizedDBManager instance.

#### `get_symbol_count(data_dir: str = 'data') -> int`
Get the number of symbols available in the data directory.

#### `get_symbol_list(data_dir: str = 'data') -> List[str]`
Get a list of all symbols available in the data directory.