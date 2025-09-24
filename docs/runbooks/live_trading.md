# Live Trading Simulation Runbook

## Overview
This runbook provides instructions for running live trading simulation (paper trading) with the AlgoTrading system.

## Prerequisites
- Python 3.9+
- Virtual environment activated
- Dependencies installed: `pip install -r requirements.txt`
- Market data streaming capability
- Broker API credentials (for live trading)

## ⚠️ IMPORTANT SAFETY NOTES

**This is for simulation only. Never use real money until thoroughly tested.**

- Always start with paper trading
- Use small amounts for initial live testing
- Monitor system continuously during live operation
- Have manual override capabilities available

## Quick Start

### 1. Paper Trading Setup
```bash
# Start paper trading simulation
python -m src.app.live_app.main \
    --mode paper \
    --symbols AXISBANK HDFCBANK \
    --strategy ma_crossover \
    --initial-capital 100000 \
    --max-position-size 10000
```

### 2. Live Trading Setup (CAUTION)
```bash
# Start live trading (USE WITH EXTREME CAUTION)
python -m src.app.live_app.main \
    --mode live \
    --symbols AXISBANK HDFCBANK \
    --strategy rsi \
    --initial-capital 50000 \
    --max-position-size 5000 \
    --risk-per-trade 0.02
```

## Configuration Options

### Trading Mode
- `--mode paper`: Paper trading (simulation only)
- `--mode live`: Live trading (real money - USE CAUTION)

### Risk Management
- `--max-position-size`: Maximum position size per trade
- `--risk-per-trade`: Maximum risk per trade (as decimal, e.g., 0.02 = 2%)
- `--daily-loss-limit`: Maximum daily loss limit
- `--total-loss-limit`: Maximum total loss limit (stops all trading)

### Market Hours
- `--start-time`: Market start time (HH:MM format)
- `--end-time`: Market end time (HH:MM format)
- `--timezone`: Timezone for market hours (default: Asia/Kolkata)

## Real-time Monitoring

### Dashboard Access
```bash
# Start web dashboard
streamlit run src/app/dashboard_app/main.py \
    --server.port 8501 \
    --server.address 0.0.0.0
```

### Key Monitoring Points
1. **Position Monitor**: Current positions and PnL
2. **Risk Dashboard**: Real-time risk metrics
3. **Trade Log**: Recent trade executions
4. **Performance Metrics**: Strategy performance over time

## Emergency Procedures

### 1. System Shutdown
```bash
# Immediate shutdown
pkill -f "live_app.main"
```

### 2. Manual Position Closure
```python
# Emergency script to close all positions
python scripts/emergency_close.py --all
```

### 3. Risk Limit Override
```bash
# Temporarily disable risk limits (NOT RECOMMENDED)
python -m src.app.live_app.main --override-risk-limits
```

## Configuration Files

### Live Trading Config
Create `config/live_trading.yaml`:
```yaml
# Risk Management
max_position_size: 10000
risk_per_trade: 0.02
daily_loss_limit: 5000
total_loss_limit: 25000

# Market Hours
start_time: "09:15"
end_time: "15:30"
timezone: "Asia/Kolkata"

# Trading Parameters
symbols:
  - AXISBANK
  - HDFCBANK
  - ICICIBANK

strategy: ma_crossover
strategy_params:
  short_window: 20
  long_window: 50

# Monitoring
enable_dashboard: true
dashboard_port: 8501
alert_email: your-email@example.com
```

### Broker Configuration
Create `config/broker.yaml`:
```yaml
# Broker Settings (for live trading)
broker_type: interactive_brokers  # or simulated
api_key: your_api_key
api_secret: your_api_secret
account_id: your_account_id

# Connection Settings
host: localhost
port: 7497
client_id: 1

# Timeout Settings
connection_timeout: 30
order_timeout: 60
```

## Daily Operations

### Pre-Market Checklist
- [ ] System health check passed
- [ ] Market data connection working
- [ ] Strategy parameters validated
- [ ] Risk limits configured
- [ ] Emergency contacts available
- [ ] Dashboard accessible

### During Market Hours
- [ ] Monitor positions continuously
- [ ] Watch for unusual market conditions
- [ ] Verify order executions
- [ ] Check system performance
- [ ] Review risk metrics

### End-of-Day Procedures
- [ ] Close all positions if required
- [ ] Generate daily performance report
- [ ] Backup logs and data
- [ ] Review strategy performance
- [ ] Update documentation if needed

## Monitoring and Alerts

### Critical Alerts
- **Position Limit Breach**: Immediate notification
- **Daily Loss Limit**: Warning and potential auto-shutdown
- **Connection Loss**: System attempts reconnection
- **Order Rejection**: Multiple rejections trigger alert

### Performance Alerts
- **Unusual Volume**: Spike in trading activity
- **Poor Execution Quality**: High slippage detected
- **Strategy Degradation**: Performance below threshold

### System Alerts
- **Memory Usage**: Above 80% triggers warning
- **CPU Usage**: High usage affects performance
- **Disk Space**: Low space affects logging

## Troubleshooting

### Connection Issues
```bash
# Test broker connection
python -c "from src.adapters.broker.simulated_broker import SimulatedBroker; print('Connection OK')"

# Test market data connection
python -c "from src.adapters.market_data.duckdb_adapter import DuckDBAdapter; print('Data connection OK')"
```

### Strategy Issues
```bash
# Validate strategy logic
python scripts/validate_strategy.py --strategy ma_crossover

# Check recent signals
python scripts/analyze_signals.py --last-hours 24
```

### Performance Issues
```bash
# Check system resources
python scripts/system_monitor.py

# Profile strategy performance
python scripts/profile_strategy.py --strategy ma_crossover
```

## Security Best Practices

### API Key Management
- Store API keys in environment variables
- Rotate keys regularly
- Use separate keys for paper/live trading
- Never commit keys to version control

### Access Control
- Use VPN for remote access
- Implement role-based permissions
- Audit all trading activities
- Monitor for unauthorized access

### Data Protection
- Encrypt sensitive configuration files
- Use secure communication protocols
- Regularly backup critical data
- Implement data retention policies

## Compliance

### Trading Regulations
- Follow exchange trading hours
- Respect position limits
- Maintain proper records
- Report as required by regulations

### Risk Controls
- Implement circuit breakers
- Set maximum order sizes
- Monitor for market manipulation
- Maintain audit trails

## Examples

### Example 1: Safe Paper Trading
```bash
python -m src.app.live_app.main \
    --mode paper \
    --symbols AXISBANK HDFCBANK \
    --strategy ma_crossover \
    --initial-capital 10000 \
    --max-position-size 1000 \
    --risk-per-trade 0.01
```

### Example 2: Conservative Live Setup
```bash
python -m src.app.live_app.main \
    --mode live \
    --symbols RELIANCE TCS \
    --strategy rsi \
    --initial-capital 50000 \
    --max-position-size 2500 \
    --risk-per-trade 0.005 \
    --daily-loss-limit 1000
```

## Emergency Contacts

### Development Team
- Primary: dev-team@company.com
- Backup: support@company.com
- Emergency: +1-555-0123

### Broker Support
- Interactive Brokers: +1-877-442-2757
- Technical Support: support@interactivebrokers.com

### System Administration
- Infrastructure: infra@company.com
- Security: security@company.com

## Support and Escalation

For immediate issues during live trading:
1. Check the troubleshooting section
2. Use emergency shutdown procedures if needed
3. Contact development team
4. Review system logs for root cause
5. Document incident for post-mortem analysis

**REMEMBER: Safety first. When in doubt, shut down and investigate.**
