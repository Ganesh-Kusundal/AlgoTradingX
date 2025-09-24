# Naming and Cleanup Guidelines

## Overview

This document provides comprehensive guidelines for cleaning up the AlgoTrading codebase, eliminating duplicates, fixing naming issues, and aligning with the new Model Hierarchy design.

## Current Issues Identified

### 1. 🚨 **Critical Duplicates Found**

#### Strategy System Duplicates
```
❌ DUPLICATE STRATEGY INTERFACES:
├── src/domain/services/trading/strategy_base.py (BaseStrategy)
├── src/infrastructure/adapters/unified_strategy_interface.py (BaseStrategy + StrategyProtocol)
├── src/domain/interfaces/istrategyexecution.py
├── src/domain/interfaces/istrategylifecycle.py
├── src/domain/interfaces/istrategyvalidation.py
├── src/domain/interfaces/istrategyreporting.py
└── src/domain/interfaces/strategy_executor_interface.py

❌ DUPLICATE STRATEGY EXECUTORS:
├── src/infrastructure/adapters/strategyexecutor.py (StrategyExecutor)
├── src/infrastructure/adapters/strategy_executor.py (TradingStrategyExecutor)
└── src/application/ports/strategy/strategy_executor_port.py

❌ DUPLICATE SIGNAL CLASSES:
├── src/domain/services/trading/strategy_base.py (Signal)
├── src/domain/interfaces/strategy/trading_signal.py (TradingSignal)
└── Multiple other signal implementations
```

#### Manager/Service/Handler Duplicates
```
❌ DUPLICATE MANAGERS (33 files with Manager/Service/Handler):
├── src/infrastructure/adapters/datamanager.py
├── src/infrastructure/adapters/portfoliomanager.py
├── src/infrastructure/adapters/configurationmanager.py
├── src/infrastructure/adapters/registry_manager.py
├── src/domain/entities/portfolio/portfolio_manager.py
├── src/domain/services/trading/strategy_manager.py
├── src/domain/services/risk/risk_manager.py
└── ... (26 more files)
```

#### Market Data Duplicates
```
❌ DUPLICATE MARKET DATA MODELS:
├── src/domain/interfaces/strategy/market_data.py (Bar, Tick)
├── src/domain/services/trading/strategy_base.py (Bar, Tick)
├── src/domain/value_objects/market_data/ (various price/volume models)
└── Multiple adapter implementations
```

### 2. 🏷️ **Naming Issues**

#### Temporal Naming Violations
```
❌ TEMPORAL NAMES FOUND:
├── src/adapters/data/traderv2_cache_adapter.py
└── References to _v2, _new, _final in comments/code
```

#### Inconsistent Naming Patterns
```
❌ INCONSISTENT PATTERNS:
├── Some files use snake_case: market_data_service.py
├── Some use PascalCase: MarketDataService
├── Some use abbreviations: duckdb_adapter.py
├── Some use full names: market_data_repository.py
```

#### Unclear Responsibility Names
```
❌ UNCLEAR NAMES:
├── src/infrastructure/adapters/engine_core.py (what kind of engine?)
├── src/infrastructure/adapters/unified_data_gateway.py (unified how?)
├── src/infrastructure/adapters/unified_strategy_interface.py (unified what?)
└── src/domain/services/trading/strategy_framework.py (framework vs service?)
```

## Cleanup Action Plan

### Phase 1: Eliminate Critical Duplicates

#### 1.1 Strategy System Consolidation
```bash
# KEEP (Canonical Domain Interface):
✅ src/domains/strategy/models/strategy.py
✅ src/domains/strategy/interfaces/strategy_interface.py
✅ src/domains/strategy/models/signal.py

# REMOVE (Duplicates):
❌ src/domain/services/trading/strategy_base.py
❌ src/infrastructure/adapters/unified_strategy_interface.py
❌ src/domain/interfaces/istrategyexecution.py
❌ src/domain/interfaces/istrategylifecycle.py
❌ src/domain/interfaces/istrategyvalidation.py
❌ src/domain/interfaces/istrategyreporting.py
❌ src/domain/interfaces/strategy_executor_interface.py

# MERGE INTO:
✅ src/domains/strategy/interfaces/strategy_interface.py (single canonical interface)
```

#### 1.2 Manager/Service Consolidation
```bash
# PORTFOLIO MANAGEMENT:
✅ KEEP: src/domains/portfolio/services/portfolio_manager.py
❌ REMOVE: src/infrastructure/adapters/portfoliomanager.py
❌ REMOVE: src/domain/entities/portfolio/portfolio_manager.py

# DATA MANAGEMENT:
✅ KEEP: src/domains/market_data/services/data_manager.py
❌ REMOVE: src/infrastructure/adapters/datamanager.py

# RISK MANAGEMENT:
✅ KEEP: src/domains/risk/services/risk_manager.py
❌ REMOVE: src/domain/services/risk/risk_manager.py

# CONFIGURATION:
✅ KEEP: src/infrastructure/configuration/config_manager.py
❌ REMOVE: src/infrastructure/adapters/configurationmanager.py
```

#### 1.3 Market Data Model Consolidation
```bash
# CANONICAL MARKET DATA MODELS:
✅ KEEP: src/domains/market_data/models/price_data.py (Bar, Tick, OHLCV)
✅ KEEP: src/domains/market_data/models/symbol.py
✅ KEEP: src/domains/market_data/models/market_data.py

# REMOVE DUPLICATES:
❌ src/domain/interfaces/strategy/market_data.py
❌ src/domain/services/trading/strategy_base.py (Bar, Tick classes)
❌ Duplicate price/volume models in value_objects
```

### Phase 2: Fix Naming Issues

#### 2.1 Remove Temporal Naming
```bash
# Rename files with temporal indicators:
mv src/adapters/data/traderv2_cache_adapter.py src/adapters/data/trader_cache_adapter.py

# Update all references in code:
find src/ -name "*.py" -exec sed -i 's/traderv2/trader/g' {} +
```

#### 2.2 Standardize Naming Conventions

**File Naming Convention:**
```
✅ CORRECT PATTERN: {domain}_{responsibility}.py
Examples:
- market_data_repository.py
- portfolio_calculator.py  
- risk_assessor.py
- strategy_executor.py

❌ AVOID:
- Abbreviations: duckdb_adapter.py → database_adapter.py
- Generic names: engine_core.py → trading_engine.py
- Unified/Base prefixes: unified_data_gateway.py → market_data_gateway.py
```

**Class Naming Convention:**
```
✅ CORRECT PATTERN: {Domain}{Responsibility}
Examples:
- MarketDataRepository
- PortfolioCalculator
- RiskAssessor
- StrategyExecutor

❌ AVOID:
- Manager suffix everywhere: Use specific responsibility names
- Base/Abstract prefixes: Use Interface suffix for contracts
- Unified/Generic names: Be specific about domain
```

#### 2.3 Rename Unclear Files
```bash
# Infrastructure Layer:
mv src/infrastructure/adapters/engine_core.py src/infrastructure/adapters/trading_engine.py
mv src/infrastructure/adapters/unified_data_gateway.py src/infrastructure/adapters/market_data_gateway.py
mv src/infrastructure/adapters/unified_strategy_interface.py → DELETE (duplicate)

# Domain Layer:
mv src/domain/services/trading/strategy_framework.py src/domain/services/trading/strategy_service.py

# Application Layer:
# Files are generally well-named, minor adjustments needed
```

### Phase 3: Implement New Model Hierarchy

#### 3.1 Create New Domain Structure
```bash
# Create new domain directories:
mkdir -p src/domains/{market_data,trading,portfolio,risk,strategy}/{models,services,events,interfaces}

# Move files to appropriate domains:
# Market Data Domain
mv src/domain/value_objects/market_data/* src/domains/market_data/models/
mv src/domain/services/market_data/* src/domains/market_data/services/
mv src/domain/events/market_data/* src/domains/market_data/events/

# Trading Domain  
mv src/domain/entities/trading/* src/domains/trading/models/
mv src/domain/services/trading/* src/domains/trading/services/
mv src/domain/events/trading/* src/domains/trading/events/

# Portfolio Domain
mv src/domain/entities/portfolio/* src/domains/portfolio/models/
mv src/domain/services/portfolio/* src/domains/portfolio/services/
mv src/domain/events/portfolio/* src/domains/portfolio/events/

# Risk Domain
mv src/domain/entities/risk/* src/domains/risk/models/
mv src/domain/services/risk/* src/domains/risk/services/
mv src/domain/events/risk/* src/domains/risk/events/

# Strategy Domain (Orchestrator)
mv src/domain/strategies/* src/domains/strategy/models/
mv src/domain/interfaces/strategy/* src/domains/strategy/interfaces/
```

#### 3.2 Update Import Statements
```python
# OLD IMPORTS (to be replaced):
from src.domain.services.trading.strategy_base import BaseStrategy
from src.infrastructure.adapters.unified_strategy_interface import StrategyProtocol
from src.domain.value_objects.market_data.price import Price

# NEW IMPORTS (canonical):
from src.domains.strategy.interfaces.strategy_interface import IStrategy
from src.domains.market_data.models.price_data import Price
from src.domains.trading.models.order import Order
from src.domains.portfolio.models.portfolio import Portfolio
from src.domains.risk.models.risk_profile import RiskProfile
```

## Naming Standards Reference

### 1. Domain Model Naming

#### Value Objects (Immutable)
```python
✅ CORRECT:
class Price(ValueObject):
class Quantity(ValueObject):
class TradingSignal(ValueObject):
class RiskMetrics(ValueObject):

❌ AVOID:
class PriceValue, class PriceData, class PriceInfo
```

#### Entities (Mutable with Identity)
```python
✅ CORRECT:
class Order(Entity):
class Portfolio(Entity):
class Strategy(Entity):
class Position(Entity):

❌ AVOID:
class OrderEntity, class OrderModel, class OrderData
```

#### Aggregates (Consistency Boundaries)
```python
✅ CORRECT:
class Portfolio(AggregateRoot):  # Manages positions
class Strategy(AggregateRoot):   # Manages signals and execution
class RiskProfile(AggregateRoot): # Manages risk limits

❌ AVOID:
class PortfolioAggregate, class PortfolioRoot
```

### 2. Service Naming

#### Domain Services (Business Logic)
```python
✅ CORRECT:
class PortfolioCalculator:      # Calculates portfolio metrics
class RiskAssessor:            # Assesses risk levels
class SignalGenerator:         # Generates trading signals
class OrderValidator:          # Validates order business rules

❌ AVOID:
class PortfolioService, class PortfolioManager (too generic)
```

#### Application Services (Use Case Orchestration)
```python
✅ CORRECT:
class TradingOrchestrator:     # Orchestrates trading workflow
class BacktestOrchestrator:    # Orchestrates backtesting
class StrategyExecutor:        # Executes strategy use cases

❌ AVOID:
class TradingService, class TradingManager (too generic)
```

#### Infrastructure Services (Technical Concerns)
```python
✅ CORRECT:
class DatabaseAdapter:         # Database access
class BrokerGateway:          # Broker integration
class EventBus:               # Event publishing
class ConfigurationLoader:    # Configuration loading

❌ AVOID:
class DatabaseService, class BrokerService (confusing with domain services)
```

### 3. Interface Naming

#### Domain Interfaces
```python
✅ CORRECT:
class IStrategy(ABC):          # Strategy contract
class IOrderRepository(ABC):   # Order persistence contract
class IRiskCalculator(ABC):    # Risk calculation contract

❌ AVOID:
class StrategyInterface, class AbstractStrategy, class BaseStrategy
```

#### Application Ports
```python
✅ CORRECT:
class MarketDataPort(ABC):     # Inbound port for market data
class BrokerGateway(ABC):      # Outbound port for broker
class NotificationGateway(ABC): # Outbound port for notifications

❌ AVOID:
class MarketDataInterface, class BrokerInterface
```

### 4. File and Directory Naming

#### Directory Structure
```
✅ CORRECT:
src/domains/market_data/models/
src/domains/trading/services/
src/application/use_cases/portfolio/
src/infrastructure/adapters/brokers/

❌ AVOID:
src/core/, src/common/, src/utils/ (too generic)
```

#### File Names
```
✅ CORRECT:
portfolio_calculator.py       # Clear responsibility
market_data_repository.py     # Clear domain and responsibility
trading_orchestrator.py       # Clear role

❌ AVOID:
portfolio_manager.py          # Too generic
data_handler.py              # Unclear domain
engine.py                    # Too generic
```

## Validation Checklist

### Pre-Cleanup Validation
```bash
# 1. Count current duplicates
find src/ -name "*.py" -exec grep -l "class.*Strategy" {} + | wc -l
find src/ -name "*.py" -exec grep -l "class.*Manager" {} + | wc -l
find src/ -name "*.py" -exec grep -l "class.*Service" {} + | wc -l

# 2. Find temporal naming
find src/ -name "*_v2*" -o -name "*_new*" -o -name "*_final*"

# 3. Find unclear names
find src/ -name "*unified*" -o -name "*base*" -o -name "*core*"
```

### Post-Cleanup Validation
```bash
# 1. Verify single canonical interfaces
find src/domains/strategy/interfaces/ -name "*.py" | wc -l  # Should be ~3-5 files
find src/ -name "*.py" -exec grep -l "class.*BaseStrategy" {} +  # Should be empty

# 2. Verify proper domain separation
find src/domains/market_data/ -name "*.py" -exec grep -l "from.*trading" {} +  # Should be empty
find src/domains/trading/ -name "*.py" -exec grep -l "from.*portfolio" {} +    # Should be empty

# 3. Verify naming consistency
find src/ -name "*_v2*" -o -name "*_new*" -o -name "*_final*"  # Should be empty
find src/ -name "*unified*" -o -name "*base*" | grep -v __pycache__  # Should be minimal
```

## Implementation Priority

### 🔥 **HIGH PRIORITY (Week 1)**
1. **Strategy System Consolidation** - Eliminate 7+ duplicate strategy interfaces
2. **Remove Temporal Naming** - Fix _v2, _new violations
3. **Manager/Service Deduplication** - Consolidate 33+ manager classes

### 🔶 **MEDIUM PRIORITY (Week 2)**
1. **Market Data Model Consolidation** - Single source of truth for Bar/Tick/Price
2. **Rename Unclear Files** - Fix unified_*, engine_core, etc.
3. **Create New Domain Structure** - Implement domains/ hierarchy

### 🔵 **LOW PRIORITY (Week 3)**
1. **Update All Import Statements** - Point to canonical locations
2. **Add Interface Documentation** - Document canonical interfaces
3. **Create Migration Scripts** - Automate remaining renames

## Success Metrics

### Before Cleanup
- **Strategy Interfaces**: 7+ duplicate implementations
- **Manager Classes**: 33+ files with Manager/Service/Handler
- **Temporal Names**: 8+ files with version indicators
- **Unclear Names**: 10+ files with unified/base/core prefixes

### After Cleanup
- **Strategy Interfaces**: 1 canonical interface (IStrategy)
- **Manager Classes**: <10 with clear responsibilities
- **Temporal Names**: 0 files with version indicators
- **Unclear Names**: 0 files with generic prefixes

### Quality Gates
- ✅ All tests pass after each phase
- ✅ No circular dependencies introduced
- ✅ Clean Architecture dependency rules maintained
- ✅ Single Responsibility Principle enforced
- ✅ Domain boundaries clearly defined

This cleanup will result in a maintainable, well-organized codebase that follows the new Model Hierarchy design and eliminates the current naming and duplication issues.

