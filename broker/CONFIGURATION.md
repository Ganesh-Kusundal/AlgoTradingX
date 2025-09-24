# Broker Module Configuration Guide

## Overview

This guide covers the configuration and setup required to use the Broker module with DhanHQ API integration. Proper configuration ensures secure credential management and reliable broker connections.

## Prerequisites

### System Requirements
- Python 3.8 or higher
- Access to DhanHQ API credentials
- Internet connection for API calls

### Dependencies
```bash
pip install Dhan_Tradehull dhanhq python-dotenv
```

## Environment Setup

### 1. Project Structure

Ensure your project has the following structure:
```
/your-project/
├── broker/
│   ├── __init__.py
│   ├── tradehull_broker.py
│   └── examples/
├── .env                    # Environment variables
├── broker_config.env       # Alternative config file
└── your_main_script.py
```

### 2. Environment Variables

Create a `.env` file in your project root with the following variables:

```bash
# DhanHQ API Credentials
DHAN_CLIENT_ID=your_actual_client_id_here
DHAN_API_TOKEN=your_actual_access_token_here

# Optional: Additional Configuration
LOG_LEVEL=INFO
BROKER_TIMEOUT=30
MAX_RETRIES=3
```

### 3. Alternative Configuration File

You can also create a `broker_config.env` file in your project root:

```bash
# broker_config.env
DHAN_CLIENT_ID=your_client_id
DHAN_API_TOKEN=your_access_token
```

## Credential Management

### Obtaining DhanHQ Credentials

1. **Sign up for DhanHQ account**
   - Visit DhanHQ website
   - Complete account registration
   - Verify your account

2. **Generate API credentials**
   - Log into DhanHQ dashboard
   - Navigate to API section
   - Generate Client ID and Access Token
   - Note down credentials securely

3. **Security Best Practices**
   - Never commit credentials to version control
   - Use environment variables for sensitive data
   - Rotate tokens regularly
   - Use different credentials for development/staging/production

### Environment Variable Precedence

The broker module loads credentials in the following order:
1. `.env` file in project root
2. `broker_config.env` file in project root
3. System environment variables
4. Shell environment variables

## Configuration Options

### Basic Configuration

```python
from broker import get_broker

# Basic usage with environment variables
broker = get_broker()
```

### Advanced Configuration

```python
import os

# Override credentials programmatically (not recommended for production)
os.environ['DHAN_CLIENT_ID'] = 'your_client_id'
os.environ['DHAN_API_TOKEN'] = 'your_access_token'

broker = get_broker()
```

### Force New Instance

```python
# Force creation of new broker instance
broker = get_broker(force_new=True)
```

## Connection Testing

### Basic Connection Test

```python
from broker import get_broker

try:
    broker = get_broker()
    is_connected = broker.is_connected()
    print(f"Connection status: {is_connected}")

    if is_connected:
        print("✅ Broker connection successful")
    else:
        print("❌ Broker connection failed")

except Exception as e:
    print(f"❌ Connection error: {e}")
```

### Comprehensive Health Check

```python
def health_check():
    """Perform comprehensive broker health check."""
    try:
        broker = get_broker()

        # Test 1: Basic connection
        connected = broker.is_connected()
        print(f"Connection: {'✅' if connected else '❌'}")

        # Test 2: Balance check
        try:
            balance = broker.get_balance()
            print(f"Balance check: ✅ (₹{balance})")
        except Exception as e:
            print(f"Balance check: ❌ ({e})")

        # Test 3: Quote data
        try:
            quote = broker.get_quote_data("TCS")
            print(f"Quote data: {'✅' if quote else '❌'}")
        except Exception as e:
            print(f"Quote data: ❌ ({e})")

        # Test 4: Historical data
        try:
            data = broker.get_historical_data(
                tradingsymbol="TCS",
                timeframe="5",
                exchange="NSE",
                start_date="2025-01-01",
                end_date="2025-01-02"
            )
            print(f"Historical data: {'✅' if data else '❌'}")
        except Exception as e:
            print(f"Historical data: ❌ ({e})")

    except Exception as e:
        print(f"❌ Health check failed: {e}")

health_check()
```

## Troubleshooting Configuration Issues

### Common Configuration Problems

#### 1. "DHAN_CLIENT_ID not found in environment variables"

**Symptoms:**
```
ValueError: DHAN_CLIENT_ID not found in environment variables
```

**Solutions:**
- Check if `.env` file exists in project root
- Verify `.env` file contains correct variable names
- Ensure no typos in variable names
- Check file permissions on `.env` file

**Example `.env` file:**
```bash
# Correct format
DHAN_CLIENT_ID=ABC123
DHAN_API_TOKEN=xyz789

# Incorrect format (will cause errors)
dhan_client_id=ABC123  # Wrong case
DHAN CLIENT ID=ABC123  # Spaces not allowed
```

#### 2. "Authentication failed with provided credentials"

**Symptoms:**
```
Exception: Authentication failed with provided credentials
```

**Solutions:**
- Verify credentials are correct
- Check if credentials are active
- Ensure no extra spaces or characters
- Try regenerating credentials from DhanHQ dashboard

**Debug steps:**
```python
# Check credential format
client_id = os.environ.get("DHAN_CLIENT_ID", "").strip()
access_token = os.environ.get("DHAN_API_TOKEN", "").strip()

print(f"Client ID length: {len(client_id)}")
print(f"Access token length: {len(access_token)}")
print(f"Client ID preview: {client_id[:10]}...")
```

#### 3. "Invalid credentials provided"

**Symptoms:**
```
Exception: Invalid credentials provided
```

**Solutions:**
- Ensure credentials are for the correct environment
- Check if demo credentials are being used in production
- Verify account is active and not suspended

### Environment-Specific Configuration

#### Development Environment

```bash
# .env.development
DHAN_CLIENT_ID=dev_client_id
DHAN_API_TOKEN=dev_access_token
LOG_LEVEL=DEBUG
```

#### Production Environment

```bash
# .env.production
DHAN_CLIENT_ID=prod_client_id
DHAN_API_TOKEN=prod_access_token
LOG_LEVEL=WARNING
```

#### Loading Environment-Specific Files

```python
import os
from dotenv import load_dotenv

# Load environment-specific configuration
env = os.environ.get('ENV', 'development')
env_file = f'.env.{env}'

if os.path.exists(env_file):
    load_dotenv(env_file)
else:
    load_dotenv('.env')  # Fallback to default

from broker import get_broker
broker = get_broker()
```

## Security Considerations

### Credential Security

1. **Never commit credentials to version control**
   ```bash
   # .gitignore
   .env
   broker_config.env
   *.key
   *.pem
   ```

2. **Use strong, unique credentials**
   - Generate separate credentials for each environment
   - Use complex tokens with high entropy
   - Rotate credentials regularly

3. **Environment isolation**
   - Development, staging, and production should have separate credentials
   - Use different DhanHQ accounts for different environments

### Network Security

1. **Use HTTPS for all API calls**
   - The broker module automatically uses secure connections
   - No additional configuration required

2. **Rate limiting**
   - Implement rate limiting in your application
   - Respect DhanHQ API limits

3. **Error handling**
   - Don't expose sensitive information in error messages
   - Log errors securely without revealing credentials

## Performance Configuration

### Connection Pooling

```python
# Use singleton pattern for connection pooling
broker = get_broker()  # Reuses existing connection
```

### Timeout Configuration

```python
import requests

# Configure timeouts (if using requests directly)
broker._tradehull.session.timeout = 30  # 30 second timeout
```

### Retry Configuration

```python
# Implement retry logic for transient failures
import time

def robust_broker_call(func, max_retries=3, delay=1):
    """Execute broker call with retry logic."""
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if attempt == max_retries - 1:
                raise e
            print(f"Attempt {attempt + 1} failed: {e}")
            time.sleep(delay * (2 ** attempt))  # Exponential backoff

# Usage
result = robust_broker_call(lambda: broker.get_quote_data("TCS"))
```

## Monitoring and Logging

### Basic Logging Setup

```python
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('broker.log'),
        logging.StreamHandler()
    ]
)

# Create logger
logger = logging.getLogger('broker_module')
```

### Advanced Monitoring

```python
class BrokerMonitor:
    """Monitor broker operations and performance."""

    def __init__(self):
        self.operations = []
        self.errors = []

    def log_operation(self, operation, start_time, end_time, success):
        """Log broker operation."""
        duration = end_time - start_time
        self.operations.append({
            'operation': operation,
            'duration': duration,
            'success': success,
            'timestamp': datetime.now()
        })

    def get_stats(self):
        """Get operation statistics."""
        total_ops = len(self.operations)
        successful_ops = len([op for op in self.operations if op['success']])
        avg_duration = sum(op['duration'] for op in self.operations) / total_ops if total_ops > 0 else 0

        return {
            'total_operations': total_ops,
            'success_rate': successful_ops / total_ops if total_ops > 0 else 0,
            'average_duration': avg_duration,
            'error_count': len(self.errors)
        }

# Usage
monitor = BrokerMonitor()

start_time = time.time()
try:
    result = broker.get_quote_data("TCS")
    monitor.log_operation('get_quote_data', start_time, time.time(), True)
except Exception as e:
    monitor.log_operation('get_quote_data', start_time, time.time(), False)
    monitor.errors.append(str(e))

print("Broker stats:", monitor.get_stats())
```

## Migration and Updates

### Upgrading Configuration

When upgrading the broker module:

1. **Backup current configuration**
   ```bash
   cp .env .env.backup
   cp broker_config.env broker_config.env.backup
   ```

2. **Update environment variables**
   - Check for new required variables
   - Update variable names if changed
   - Test with new configuration

3. **Test thoroughly**
   ```bash
   python -c "from broker import get_broker; print('✅ Config valid' if get_broker() else '❌ Config invalid')"
   ```

### Version Compatibility

- **v1.x**: Basic Tradehull integration
- **v2.x**: Added 20-level depth support
- **v3.x**: Async operations and advanced error handling

Ensure your configuration matches the module version you're using.

## Support and Resources

### Getting Help

1. **Check the logs**
   - Enable debug logging: `LOG_LEVEL=DEBUG`
   - Check broker.log for detailed error information

2. **Test with minimal example**
   ```python
   # Minimal test case
   from broker import get_broker
   broker = get_broker()
   print("Connection test:", broker.is_connected())
   ```

3. **Community resources**
   - DhanHQ API documentation
   - Python community forums
   - GitHub issues for specific problems

### Additional Resources

- [DhanHQ API Documentation](https://dhanhq.co/docs)
- [Python Environment Variables Guide](https://docs.python.org/3/library/os.html)
- [dotenv Python Package](https://pypi.org/project/python-dotenv/)

---

*Configuration last updated: 2025-01-11*

*For the latest configuration options, check the broker module documentation.*
