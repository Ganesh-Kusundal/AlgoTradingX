# Technical Design — Algo Trading System v2: SQLite Database Integration with /data Directory

## Architecture Context
v2 modifies the v1 architecture to use SQLite as the lightweight, serverless database backend for the securities master (adapting Ch. 7.8 MySQL to SQLite for self-contained setup), while centering all data operations around the provided /data minute CSV files (e.g., AXISBANK_minute.csv, HDFCBANK_minute.csv for 50+ Indian equities) as the exclusive source. The event-driven core remains, but data flow is reoriented to local CSV loading/parsing from /data, SQLite ingestion for querying, and minute-specific processing, adapting all book concepts (Ch. 3-16) to this dataset without external dependencies. DDD layers: Domain (book entities), Application (CLI/Backtest with /data/SQLite loaders), Infrastructure (/data CSV handlers + SQLite for storage), Presentation (CLI/Streamlit loading from /data).

- **Domain Layer**: Core entities (Events, Strategies, Portfolio) unchanged, but signals/risk calcs reference /data-derived data stored in SQLite (e.g., minute returns for Kelly Ch. 13.2.1).
- **Application
