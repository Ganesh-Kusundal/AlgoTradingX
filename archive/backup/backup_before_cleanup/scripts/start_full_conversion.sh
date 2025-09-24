#!/bin/bash

# Full Hive Partition Conversion Script
# This script runs the complete conversion of all 497 stock symbols

echo "========================================"
echo "STARTING FULL HIVE PARTITION CONVERSION"  
echo "========================================"
echo "$(date): Starting conversion of 497 stock symbols"
echo "Estimated time: 4-6 hours"
echo "Output directory: data_hive_5min"

# Navigate to the correct directory
cd /Users/apple/Downloads/AlgoTrading

# Clean any previous conversion
echo "$(date): Cleaning previous conversion..."
rm -rf data_hive_5min
rm -f production_hive_conversion.log
rm -f hive_conversion_results.txt

# Start the conversion with optimized settings
echo "$(date): Starting conversion process..."
python3 scripts/run_hive_conversion.py \
    --source-dir data \
    --target-dir data_hive_5min \
    --compression snappy \
    --max-workers 8 \
    2>&1 | tee conversion_progress.log

# Check if conversion was successful
if [ $? -eq 0 ]; then
    echo "$(date): ✅ Conversion completed successfully!"
    
    # Run analysis
    echo "$(date): Running post-conversion analysis..."
    python3 scripts/analyze_hive_data.py --hive-dir data_hive_5min --summary --validate --performance > conversion_analysis.txt
    
    # Show final summary
    echo "$(date): Final summary:"
    tail -20 hive_conversion_results.txt
    
    echo ""
    echo "========================================"
    echo "CONVERSION COMPLETED SUCCESSFULLY!"
    echo "========================================"
    echo "Output: data_hive_5min/ directory"
    echo "Logs: conversion_progress.log, production_hive_conversion.log"
    echo "Analysis: conversion_analysis.txt"
    echo ""
    echo "You can now query your data using:"
    echo "python3 scripts/analyze_hive_data.py --symbol RELIANCE"
    echo "python3 scripts/analyze_hive_data.py --date 2024-01-15"
    
else
    echo "$(date): ❌ Conversion failed! Check logs for details."
    echo "Logs available in: conversion_progress.log, production_hive_conversion.log"
fi

echo "$(date): Script completed."