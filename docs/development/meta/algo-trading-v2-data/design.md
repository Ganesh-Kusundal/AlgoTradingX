# Technical Design — Algo Trading System v2: /data Directory Integration

## Architecture Context
v2 revises the v1 architecture to make the /data directory the exclusive data source, ensuring all components (data handling, modeling, strategies, risk, optimization) operate solely on these real minute-level CSV files (e.g., AXISBANK_minute.csv, HDFCBANK_minute.csv for 50+ Indian equities). The event-driven core remains, but data flow is reoriented to local CSV loading/parsing, MySQL ingestion for querying, and minute-specific processing, adapting book concepts (Ch. 3-16) to this dataset without external dependencies. DDD layers: Domain (book entities unchanged), Application (CLI/Backtest with /data loaders), Infrastructure (/data CSV handlers + MySQL for storage), Presentation (CLI/Streamlit loading from /data).

- **Domain Layer**: Core entities (Events, Strategies, Portfolio) unchanged, but signals/risk calcs reference /data-derived data (e.g., minute returns for Kelly Ch. 13.2.1).
- **Application Layer**: Backtest loads from /data CSVs; optimize/CV on /data minute subsets; CLI commands specify /data paths.
- **Infrastructure Layer**: CSVDataHandler extension for /data batch load; MySQL for /data import/query (Ch. 7.8 schema for minute data).
- **Presentation Layer**: CLI/Streamlit with /data file selectors; no live feeds—static /data playback.

SOLID:
- **SRP**: CSVLoader separate from MySQLImporter; DataValidator for /data-specific checks (Ch. 8.5).
- **OCP**: DataHandler ABC with CSVMinuteHandler subclass for /data.
- **LSP**: CSVMinuteHandler substitutes base DataHandler in Backtest.
- **ISP**: Narrow CSVLoader interface (load_file(path) → DataFrame).
- **DIP**: Depend on DataSource ABC (CSVMinuteHandler implements it).

Patterns:
- **Observer**: Event queue for /data stream playback (minute events from CSVs).
- **Factory**: CSVFactory for /data files (load by symbol/path).
- **Repository**: CSVRepository for /data access (load/query without MySQL if small).
- **Adapter**: PandasAdapter for /data CSV to DataFrame format.

No HFT hardware (Ch. 4.2.3 sim via sequential CSV read).

## Data Flow
1. **Input**:
   - Exclusive /data CSVs: Batch load all minute files (e.g., pd.read_csv('/data/AXISBANK_minute.csv')); no external APIs/yfinance.
   - Params: CLI JSON; /data paths absolute (e.g., --data-files '/data/HDFCBANK_minute.csv,/data/ICICIBANK_minute.csv').
   - Real validation: Local /data checks (Ch. 8.5: NaNs forward-fill, outliers log); assume /data is clean/real.

2. **Processing**:
   - Event loop: Load /data CSVs → MarketEvents (minute bars) → Strategy (Ch. 9-11 models on /data data, e.g., ADF on TCS_minute.csv) → Signals (Ch. 15: MA on AXISBANK, pairs on HDFCBANK/ICICI).
   - Data: Minute cleaning (Ch. 8.5 outliers/NaNs/volume); MySQL ingest from /data (Ch. 7.8: batch insert all files); query /data-derived tables.
   - Strategy