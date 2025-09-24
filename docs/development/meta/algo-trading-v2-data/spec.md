# Feature Specification — New Plan v2: /data Directory Integration for Algo Trading System

## Problem Statement
Create a new plan (v2) for the Algo Trading System by modifying the v1 plan to integrate the provided real minute-level CSV data files in the `/data` directory (e.g., AXISBANK_minute.csv, HDFCBANK_minute.csv, covering 50+ Indian equities) as the exclusive primary data source for all system operations, including data ingestion, statistical modeling, strategy development and execution, risk assessment, performance measurement, optimization, and comprehensive validation, ensuring the entire workflow uses this dataset to simulate and test high-frequency trading strategies while fully adhering to the book's concepts (Ch. 3-16) from "Successful Algorithmic Trading" and the strict rules for real-data driven development with complete meta-file documentation.

## Scope
- In Scope:
  - Plan Revision: Create a complete set of meta files (SPEC, DESIGN, TASKS, STEERING_NOTES, TRACEABILITY, DIFF_REVIEW, COMMIT_MESSAGE) under meta/algo-trading-v2-data/ that revise the v1 plan to make /data the central and only data source, removing all external dependencies (e.g., yfinance) and adapting all workflows to load/parse/validate these CSV files directly.
  - Data Integration Planning: Specify mechanisms for loading the /data minute CSVs (e.g., batch pandas.read_csv for all files), validation (Ch. 8.5 quality checks on minute data), and MySQL ingestion (Ch. 7.8 schema tailored to minute equities), ensuring scalability for 50+ symbols and minute-level granularity.
  - Model and Strategy Adaptation: Plan for all modeling (Ch. 9-11) and strategies (Ch. 15) to use /data exclusively (e.g., ADF on TCS_minute.csv Ch. 10.1.