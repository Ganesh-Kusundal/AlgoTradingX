# 🎯 AlgoTrading Demos & Examples

This directory contains demonstration scripts and examples showing how to use the AlgoTrading system.

## 📁 Demo Files

### 🗄️ Database Demos
- **demo_centralized_db.py** - Centralized database operations demo
- **example_centralized_db.py** - Centralized database usage example

### 🔍 Scanner Demos
- **demo_scanner.py** - Trading scanner functionality demo

### 🚀 Engine Examples
- **example_unified_engine.py** - Unified trading engine example
- **example_mac_backtest.py** - Mac-specific backtesting example

## 🚀 Running Demos

### Prerequisites
1. Ensure you have the virtual environment activated:
   ```bash
   source .venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Database Demo
```bash
python demos/demo_centralized_db.py
```

### Scanner Demo
```bash
python demos/demo_scanner.py
```

### Backtesting Example
```bash
python demos/example_mac_backtest.py
```

## 📖 Usage Examples

### Basic Database Operations
```python
from demos.example_centralized_db import main
main()
```

### Scanner Usage
```python
from demos.demo_scanner import run_scanner_demo
run_scanner_demo()
```

## ⚠️ Notes

- These are demonstration scripts and should not be used in production
- Some demos may require specific data files to be present
- Check individual demo files for specific requirements
- For production usage, refer to the main source code in `src/`

## 🔗 Related Documentation

- [Main README](../README.md)
- [API Documentation](../docs/api/)
- [User Guides](../docs/user_guides/)