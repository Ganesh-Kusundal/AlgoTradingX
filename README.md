# 🚀 AlgoTrading - Production-Ready Algorithmic Trading System

A sophisticated algorithmic trading platform designed for Indian stock market data analysis with real-time backtesting and live trading capabilities.

## 🎯 Overview

This project implements algorithmic trading strategies using real minute-level parquet data for Indian stocks. Key features include:

- **📊 Data Processing**: 17GB production database with 372 Indian stocks (320M+ records)
- **🔍 Trading Scanners**: Volume spikes, support/resistance levels, gap analysis
- **⚡ Backtesting Engine**: Realistic cost modeling and performance metrics
- **🛡️ Risk Management**: Portfolio optimization and risk controls
- **📈 Real-time Analysis**: Live market data processing capabilities

## 🏗️ Project Structure

```
AlgoTrading/
├── README.md                    # This file
├── pyproject.toml              # Project configuration
├── requirements.txt            # Dependencies
├── requirements-dev.txt        # Development dependencies
├── pytest.ini                 # Test configuration
├── Makefile                    # Build automation
├── src/                        # Source code
│   ├── core/                   # Core trading logic
│   ├── domain/                 # Domain models and entities
│   ├── database/               # Database operations
│   ├── scanners/               # Trading scanners
│   ├── strategies/             # Trading strategies
│   ├── indicators/             # Technical indicators
│   └── app/                    # Application interfaces
├── tests/                      # Test suite
├── docs/                       # Documentation
│   ├── architecture/           # System design docs
│   ├── development/           # Development docs
│   ├── user_guides/           # User documentation
│   ├── api/                   # API documentation
│   └── runbooks/              # Operational procedures
├── demos/                      # Demo scripts and examples
├── scripts/                    # Utility and analysis scripts
├── data/                       # Data files
├── config/                     # Configuration files
└── reports/                    # Generated reports
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Virtual environment (recommended)

### Installation

1. **Clone and setup**:
   ```bash
   git clone <repository-url>
   cd AlgoTrading
   ```

2. **Activate virtual environment**:
   ```bash
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Install development dependencies** (optional):
   ```bash
   pip install -r requirements-dev.txt
   ```

### Basic Usage

#### Running Scanners
```python
from src.scanners.volume_spike_scanner import detect_volume_spikes
spikes = detect_volume_spikes(symbols=['AAPL', 'GOOGL'], threshold=2.0)
```

#### Backtesting
```python
from src.backtesting.engine import BacktestEngine
engine = BacktestEngine()
results = engine.run_backtest(strategy, start_date, end_date)
```

#### Database Operations
```python
from src.database.duckdb_manager import query_data
data = query_data("SELECT * FROM market_data WHERE symbol = 'AAPL'")
```

## 🧪 Testing

Run the test suite:
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test categories
pytest tests/domain/          # Domain tests
pytest tests/integration/     # Integration tests
pytest tests/acceptance/      # Acceptance tests
```

## 📚 Documentation

- **[Architecture](docs/architecture/)** - System design and architecture
- **[API Documentation](docs/api/)** - API reference and examples
- **[User Guides](docs/user_guides/)** - User documentation and tutorials
- **[Development](docs/development/)** - Development documentation
- **[Runbooks](docs/runbooks/)** - Operational procedures

## 🎯 Demos & Examples

- **[Demos](demos/)** - Interactive demos and examples
- **[Scripts](scripts/)** - Utility scripts and analysis tools

## 🔧 Configuration

Configuration files are located in the `config/` directory:
- `config/settings.py` - Main configuration
- `config/constants.py` - System constants

## 📊 Data

The system uses DuckDB for efficient data storage and querying:
- **Location**: `data/` directory
- **Format**: Parquet files with DuckDB database
- **Coverage**: 372 Indian stocks, 10+ years of minute-level data

## 🚀 Production Deployment

For production deployment, see:
- [Deployment Guide](docs/deployment/)
- [Operational Runbooks](docs/runbooks/)

## 🤝 Contributing

1. Follow the development guidelines in `docs/development/`
2. Ensure all tests pass: `pytest`
3. Follow code style: `ruff check src/`
4. Update documentation as needed

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

- **Documentation**: Check the `docs/` directory
- **Issues**: Report issues in the project repository
- **Development**: See `docs/development/` for development guidelines

## 🏆 Project Status

- **✅ Core System**: Fully operational
- **✅ Domain Tests**: 100% passing
- **✅ Data Processing**: 17GB production database
- **✅ Architecture**: Production-ready design
- **🔄 Documentation**: Continuously updated

---

**Ready for production use** - The AlgoTrading system is fully functional and ready for algorithmic trading operations! 🚀