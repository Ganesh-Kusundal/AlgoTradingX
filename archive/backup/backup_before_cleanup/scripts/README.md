# Hive Partition Conversion Scripts

This directory contains scripts to convert your minute-level stock data into Hive-partitioned 5-minute timeframe data, optimized for analytical queries.

## Overview

The conversion process:
1. **Reads** 497 stock symbols from `data/*_minute.parquet` files  
2. **Resamples** from 1-minute to 5-minute OHLCV bars using proper aggregation
3. **Partitions** data by `year/month/date/symbol` in Hive format
4. **Saves** as compressed Parquet files for efficient querying

## Scripts

### 1. `convert_to_hive_partitioned.py`
Core conversion engine with parallel processing support.

**Features:**
- Multi-threaded processing for performance
- Proper OHLCV resampling (first/max/min/last/sum)
- Configurable compression (snappy, gzip, brotli)
- Comprehensive error handling and logging
- Progress tracking and ETA estimation

### 2. `run_hive_conversion.py` 
Production wrapper script for the full conversion.

**Key options:**
```bash
# Estimate processing time and requirements
python3 run_hive_conversion.py --estimate-only

# Run full conversion
python3 run_hive_conversion.py

# Test with limited files first  
python3 run_hive_conversion.py --limit-files 10

# Custom paths and settings
python3 run_hive_conversion.py --source-dir ../data --target-dir ../data_hive_5min --compression gzip
```

### 3. `analyze_hive_data.py`
Analysis and validation tool for the converted data.

**Usage examples:**
```bash
# Show data structure summary
python3 analyze_hive_data.py --summary

# Validate data quality
python3 analyze_hive_data.py --validate

# Performance tests
python3 analyze_hive_data.py --performance

# Get specific symbol data
python3 analyze_hive_data.py --symbol RELIANCE --start-date 2024-01-01 --end-date 2024-01-31

# Get all symbols for a date
python3 analyze_hive_data.py --date 2024-01-15
```

### 4. `test_hive_conversion.py`
Test script that validates the conversion logic with sample data.

```bash
# Run validation test
python3 test_hive_conversion.py
```

## Quick Start

### Step 1: Estimate Processing Requirements
```bash
cd scripts
python3 run_hive_conversion.py --estimate-only
```

### Step 2: Test with Limited Files
```bash
python3 run_hive_conversion.py --limit-files 5
```

### Step 3: Run Full Conversion
```bash
python3 run_hive_conversion.py
```

### Step 4: Validate Results
```bash
python3 analyze_hive_data.py --summary --validate
```

## Output Structure

The conversion creates this directory structure:
```
data_hive_5min/
├── year=2015/
│   ├── month=02/
│   │   ├── date=2015-02-02/
│   │   │   ├── symbol=RELIANCE/
│   │   │   │   └── data.parquet
│   │   │   ├── symbol=TCS/
│   │   │   │   └── data.parquet
│   │   │   └── ...
│   │   └── date=2015-02-03/
│   │       └── ...
│   └── ...
└── year=2025/
    └── ...
```

## Querying Hive Data

### Using pandas
```python
import pandas as pd

# Read specific symbol
df = pd.read_parquet('data_hive_5min/year=*/month=*/date=*/symbol=RELIANCE')

# Read specific date range
df = pd.read_parquet('data_hive_5min/year=2024/month=0[1-3]/date=*')

# Read with filters (requires pyarrow)
import pyarrow as pa
import pyarrow.parquet as pq

# Filter by symbol and date
table = pq.read_table(
    'data_hive_5min',
    filters=[
        ('symbol', '=', 'RELIANCE'),
        ('year', '=', '2024')
    ]
)
df = table.to_pandas()
```

### Using DuckDB (recommended for large datasets)
```python
import duckdb

conn = duckdb.connect()

# Register the hive data
conn.execute("CREATE VIEW stocks AS SELECT * FROM 'data_hive_5min/**/*.parquet'")

# Query with SQL
result = conn.execute("""
    SELECT symbol, date, close, volume 
    FROM stocks 
    WHERE symbol = 'RELIANCE' 
    AND date >= '2024-01-01' 
    ORDER BY date
""").fetchdf()
```

## Performance Tips

1. **Partition Pruning**: Always filter by year/month/date when possible
2. **Symbol Selection**: Use specific symbols rather than reading all data
3. **Compression**: Use `snappy` for balance of speed/size, `gzip` for maximum compression
4. **Parallel Processing**: Adjust `--max-workers` based on your system
5. **Memory Management**: Process data in chunks for large date ranges

## Expected Results

Based on your data (497 symbols, 2015-2025):
- **Input**: ~969K records per symbol (minute data)
- **Output**: ~194K records per symbol (5-minute data, ~20% compression)
- **Total Size**: Estimated 2-5GB (depending on compression)
- **Processing Time**: 10-30 minutes (depending on hardware)

## Troubleshooting

### Common Issues

1. **Memory errors**: Reduce `--max-workers` or process in batches
2. **Disk space**: Check available space before conversion
3. **Permission errors**: Ensure write access to target directory
4. **Import errors**: Install required packages: `pip install pandas pyarrow`

### Validation Failures

If data validation fails:
1. Check source data integrity
2. Verify date/time formats
3. Look for missing OHLCV columns
4. Check for corrupt parquet files

### Performance Issues

For slow processing:
1. Use SSD storage for better I/O
2. Increase `--max-workers` (but not beyond CPU cores)
3. Use `snappy` compression for faster processing
4. Consider splitting very large symbols into separate runs

## Log Files

The scripts generate detailed log files:
- `hive_conversion.log`: Conversion process logs
- `production_hive_conversion.log`: Production run logs
- `hive_conversion_results.txt`: Final results and analysis

## Advanced Usage

### Custom Resampling
To modify the resampling logic, edit the `resample_to_5min()` method in `convert_to_hive_partitioned.py`.

### Different Timeframes
Change the resampling frequency by modifying:
```python
resampled = df.resample('5min').agg({  # Change '5min' to desired frequency
```

### Additional Partitions
To add more partition levels (e.g., by sector), modify the `create_partition_path()` method.

## Support

For issues or questions:
1. Check the log files for detailed error messages
2. Run with `--limit-files 1` to isolate problems
3. Use the test script to validate the environment
4. Ensure all dependencies are installed correctly