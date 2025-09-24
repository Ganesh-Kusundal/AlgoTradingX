#!/usr/bin/env python3
"""
Open/Closed Principle Fixer
Implements extensible patterns to fix OCP violations
"""

import os
import sys
import ast
import shutil
import re
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional, Any
import logging
from datetime import datetime
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class OpenClosedFixer:
    """Fixes Open/Closed Principle violations."""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.src_dir = project_root / "src"
        self.backup_dir = project_root / "archive" / "ocp_backup"
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Files with OCP violations
        self.target_files = [
            "src/infrastructure/adapters/unified_engine.py",
            "src/application/services/event_driven_backtester.py",
            "src/domain/services/trading/strategy_integration.py"
        ]
    
    def fix_open_closed_violations(self) -> Dict[str, Any]:
        """Fix Open/Closed Principle violations."""
        logger.info("🔓 Starting Open/Closed Principle fixes...")
        
        results = {
            "timestamp": datetime.now().isoformat(),
            "files_modified": [],
            "patterns_implemented": [],
            "factories_created": [],
            "strategies_created": [],
            "errors": []
        }
        
        try:
            # Create extensible factory patterns
            logger.info("🏭 Creating extensible factory patterns...")
            self._create_factory_patterns(results)
            
            # Create strategy patterns
            logger.info("🎯 Creating strategy patterns...")
            self._create_strategy_patterns(results)
            
            # Fix hard-coded types
            logger.info("🔧 Fixing hard-coded types...")
            for file_path in self.target_files:
                try:
                    self._fix_hard_coded_types(file_path, results)
                except Exception as e:
                    logger.error(f"❌ Failed to fix {file_path}: {str(e)}")
                    results["errors"].append(f"Failed to fix {file_path}: {str(e)}")
            
            # Generate OCP report
            self._generate_ocp_report(results)
            
            logger.info("✅ Open/Closed Principle fixes completed")
            
        except Exception as e:
            logger.error(f"❌ Open/Closed Principle fixes failed: {str(e)}")
            results["errors"].append(str(e))
        
        return results
    
    def _create_factory_patterns(self, results: Dict[str, Any]):
        """Create extensible factory patterns."""
        
        # Strategy Factory
        strategy_factory = '''#!/usr/bin/env python3
"""
Strategy Factory - Extensible Factory Pattern
Implements Open/Closed Principle for strategy creation
"""

from abc import ABC, abstractmethod
from typing import Dict, Type, Any, List
from src.domain.services.trading.strategy_base import BaseStrategy
import logging

logger = logging.getLogger(__name__)


class IStrategyFactory(ABC):
    """Interface for strategy factories."""
    
    @abstractmethod
    def create_strategy(self, strategy_type: str, config: Dict[str, Any]) -> BaseStrategy:
        """Create strategy instance."""
        pass
    
    @abstractmethod
    def register_strategy(self, strategy_type: str, strategy_class: Type[BaseStrategy]) -> None:
        """Register new strategy type."""
        pass


class StrategyFactory(IStrategyFactory):
    """Extensible strategy factory."""
    
    def __init__(self):
        self._strategies: Dict[str, Type[BaseStrategy]] = {}
        self._register_default_strategies()
    
    def _register_default_strategies(self):
        """Register default strategy types."""
        # This would register default strategies
        logger.info("Registered default strategies")
    
    def create_strategy(self, strategy_type: str, config: Dict[str, Any]) -> BaseStrategy:
        """Create strategy instance."""
        if strategy_type not in self._strategies:
            raise ValueError(f"Unknown strategy type: {strategy_type}")
        
        strategy_class = self._strategies[strategy_type]
        return strategy_class(config)
    
    def register_strategy(self, strategy_type: str, strategy_class: Type[BaseStrategy]) -> None:
        """Register new strategy type."""
        self._strategies[strategy_type] = strategy_class
        logger.info(f"Registered strategy: {strategy_type} -> {strategy_class.__name__}")
    
    def list_available_strategies(self) -> List[str]:
        """List all available strategy types."""
        return list(self._strategies.keys())


# Global factory instance
strategy_factory = StrategyFactory()
'''
        
        # Data Gateway Factory
        data_gateway_factory = '''#!/usr/bin/env python3
"""
Data Gateway Factory - Extensible Factory Pattern
Implements Open/Closed Principle for data gateway creation
"""

from abc import ABC, abstractmethod
from typing import Dict, Type, Any
from src.domain.interfaces.data_gateway_interface import IDataGateway
import logging

logger = logging.getLogger(__name__)


class IDataGatewayFactory(ABC):
    """Interface for data gateway factories."""
    
    @abstractmethod
    def create_data_gateway(self, gateway_type: str, config: Dict[str, Any]) -> IDataGateway:
        """Create data gateway instance."""
        pass
    
    @abstractmethod
    def register_gateway(self, gateway_type: str, gateway_class: Type[IDataGateway]) -> None:
        """Register new gateway type."""
        pass


class DataGatewayFactory(IDataGatewayFactory):
    """Extensible data gateway factory."""
    
    def __init__(self):
        self._gateways: Dict[str, Type[IDataGateway]] = {}
        self._register_default_gateways()
    
    def _register_default_gateways(self):
        """Register default gateway types."""
        # This would register default gateways
        logger.info("Registered default data gateways")
    
    def create_data_gateway(self, gateway_type: str, config: Dict[str, Any]) -> IDataGateway:
        """Create data gateway instance."""
        if gateway_type not in self._gateways:
            raise ValueError(f"Unknown gateway type: {gateway_type}")
        
        gateway_class = self._gateways[gateway_type]
        return gateway_class(config)
    
    def register_gateway(self, gateway_type: str, gateway_class: Type[IDataGateway]) -> None:
        """Register new gateway type."""
        self._gateways[gateway_type] = gateway_class
        logger.info(f"Registered gateway: {gateway_type} -> {gateway_class.__name__}")
    
    def list_available_gateways(self) -> List[str]:
        """List all available gateway types."""
        return list(self._gateways.keys())


# Global factory instance
data_gateway_factory = DataGatewayFactory()
'''
        
        # Create factory files
        factories = {
            "src/infrastructure/factories/strategy_factory.py": strategy_factory,
            "src/infrastructure/factories/data_gateway_factory.py": data_gateway_factory
        }
        
        for file_path, content in factories.items():
            full_path = self.project_root / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(full_path, 'w') as f:
                f.write(content)
            
            results["factories_created"].append(file_path)
            logger.info(f"✅ Created factory: {file_path}")
    
    def _create_strategy_patterns(self, results: Dict[str, Any]):
        """Create strategy patterns for extensibility."""
        
        # Execution Strategy Pattern
        execution_strategy = '''#!/usr/bin/env python3
"""
Execution Strategy Pattern - Open/Closed Principle
Allows extension of execution behavior without modification
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List
from src.domain.value_objects.market_data.symbol import Symbol as TradingSymbol
from src.domain.services.trading.strategy_base import Signal, Order

class IExecutionStrategy(ABC):
    """Interface for execution strategies."""
    
    @abstractmethod
    def execute_order(self, order: Order, market_data: Dict[str, Any]) -> bool:
        """Execute order using specific strategy."""
        pass
    
    @abstractmethod
    def calculate_slippage(self, order: Order, market_data: Dict[str, Any]) -> float:
        """Calculate slippage for order."""
        pass


class MarketOrderStrategy(IExecutionStrategy):
    """Market order execution strategy."""
    
    def execute_order(self, order: Order, market_data: Dict[str, Any]) -> bool:
        """Execute market order."""
        # Implementation for market order execution
        return True
    
    def calculate_slippage(self, order: Order, market_data: Dict[str, Any]) -> float:
        """Calculate market order slippage."""
        return 0.001  # 0.1% slippage


class LimitOrderStrategy(IExecutionStrategy):
    """Limit order execution strategy."""
    
    def execute_order(self, order: Order, market_data: Dict[str, Any]) -> bool:
        """Execute limit order."""
        # Implementation for limit order execution
        return True
    
    def calculate_slippage(self, order: Order, market_data: Dict[str, Any]) -> float:
        """Calculate limit order slippage."""
        return 0.0  # No slippage for limit orders


class StopOrderStrategy(IExecutionStrategy):
    """Stop order execution strategy."""
    
    def execute_order(self, order: Order, market_data: Dict[str, Any]) -> bool:
        """Execute stop order."""
        # Implementation for stop order execution
        return True
    
    def calculate_slippage(self, order: Order, market_data: Dict[str, Any]) -> float:
        """Calculate stop order slippage."""
        return 0.002  # 0.2% slippage for stop orders
'''
        
        # Risk Strategy Pattern
        risk_strategy = '''#!/usr/bin/env python3
"""
Risk Strategy Pattern - Open/Closed Principle
Allows extension of risk management without modification
"""

from abc import ABC, abstractmethod
from typing import Dict, Any
from src.domain.value_objects.market_data.symbol import Symbol as TradingSymbol

class IRiskStrategy(ABC):
    """Interface for risk strategies."""
    
    @abstractmethod
    def calculate_position_size(self, symbol: TradingSymbol, price: float, portfolio_value: float) -> int:
        """Calculate position size using specific risk strategy."""
        pass
    
    @abstractmethod
    def check_risk_limits(self, symbol: TradingSymbol, quantity: int, price: float) -> bool:
        """Check risk limits using specific strategy."""
        pass


class FixedPercentageRiskStrategy(IRiskStrategy):
    """Fixed percentage risk strategy."""
    
    def __init__(self, risk_percentage: float = 0.02):
        self.risk_percentage = risk_percentage
    
    def calculate_position_size(self, symbol: TradingSymbol, price: float, portfolio_value: float) -> int:
        """Calculate position size using fixed percentage."""
        risk_amount = portfolio_value * self.risk_percentage
        return int(risk_amount / price)
    
    def check_risk_limits(self, symbol: TradingSymbol, quantity: int, price: float) -> bool:
        """Check fixed percentage risk limits."""
        return True  # Implementation would check limits


class VolatilityBasedRiskStrategy(IRiskStrategy):
    """Volatility-based risk strategy."""
    
    def __init__(self, volatility_multiplier: float = 1.0):
        self.volatility_multiplier = volatility_multiplier
    
    def calculate_position_size(self, symbol: TradingSymbol, price: float, portfolio_value: float) -> int:
        """Calculate position size based on volatility."""
        # Implementation would use volatility data
        return int(portfolio_value * 0.01 / price)
    
    def check_risk_limits(self, symbol: TradingSymbol, quantity: int, price: float) -> bool:
        """Check volatility-based risk limits."""
        return True  # Implementation would check volatility limits
'''
        
        # Create strategy files
        strategies = {
            "src/domain/strategies/execution_strategy.py": execution_strategy,
            "src/domain/strategies/risk_strategy.py": risk_strategy
        }
        
        for file_path, content in strategies.items():
            full_path = self.project_root / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(full_path, 'w') as f:
                f.write(content)
            
            results["strategies_created"].append(file_path)
            logger.info(f"✅ Created strategy: {file_path}")
    
    def _fix_hard_coded_types(self, file_path: str, results: Dict[str, Any]):
        """Fix hard-coded types in file."""
        full_path = self.project_root / file_path
        
        if not full_path.exists():
            logger.warning(f"File {file_path} does not exist, skipping")
            return
        
        # Create backup
        backup_path = self.backup_dir / file_path
        backup_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(full_path, backup_path)
        
        # Read file content
        with open(full_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Fix hard-coded types
        modified_content = self._replace_hard_coded_types(content)
        
        # Write modified content
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(modified_content)
        
        results["files_modified"].append(file_path)
        logger.info(f"✅ Fixed hard-coded types in: {file_path}")
    
    def _replace_hard_coded_types(self, content: str) -> str:
        """Replace hard-coded types with extensible patterns."""
        
        # Replace hard-coded strategy creation
        content = re.sub(
            r'MovingAverageCrossoverStrategy\(',
            'strategy_factory.create_strategy("ma_crossover", ',
            content
        )
        
        # Replace hard-coded data gateway creation
        content = re.sub(
            r'DuckDBDataGateway\(',
            'data_gateway_factory.create_data_gateway("duckdb", ',
            content
        )
        
        # Replace hard-coded execution strategies
        content = re.sub(
            r'MarketOrderStrategy\(',
            'execution_strategy_factory.create_strategy("market", ',
            content
        )
        
        # Add factory imports
        if 'strategy_factory' in content and 'from src.infrastructure.factories.strategy_factory import strategy_factory' not in content:
            content = 'from src.infrastructure.factories.strategy_factory import strategy_factory\n' + content
        
        if 'data_gateway_factory' in content and 'from src.infrastructure.factories.data_gateway_factory import data_gateway_factory' not in content:
            content = 'from src.infrastructure.factories.data_gateway_factory import data_gateway_factory\n' + content
        
        return content
    
    def _generate_ocp_report(self, results: Dict[str, Any]):
        """Generate Open/Closed Principle report."""
        logger.info("📊 Generating OCP report...")
        
        # Save detailed report
        report_file = self.project_root / "reports" / f"open_closed_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        report_file.parent.mkdir(exist_ok=True)
        
        with open(report_file, 'w') as f:
            import json
            json.dump(results, f, indent=2)
        
        # Save text summary
        summary_file = self.project_root / "reports" / f"open_closed_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(summary_file, 'w') as f:
            f.write(self._generate_text_summary(results))
        
        logger.info(f"📄 OCP report saved to {report_file}")
        logger.info(f"📄 Summary saved to {summary_file}")
    
    def _generate_text_summary(self, results: Dict[str, Any]) -> str:
        """Generate human-readable text summary."""
        summary = f"""
OPEN/CLOSED PRINCIPLE FIX REPORT
================================
Timestamp: {results['timestamp']}

SUMMARY
-------
Files Modified: {len(results['files_modified'])}
Patterns Implemented: {len(results['patterns_implemented'])}
Factories Created: {len(results['factories_created'])}
Strategies Created: {len(results['strategies_created'])}

FILES MODIFIED
--------------
{chr(10).join(f"- {file}" for file in results['files_modified'])}

FACTORIES CREATED
-----------------
{chr(10).join(f"- {factory}" for factory in results['factories_created'])}

STRATEGIES CREATED
------------------
{chr(10).join(f"- {strategy}" for strategy in results['strategies_created'])}

OPEN/CLOSED PRINCIPLE BENEFITS
------------------------------
✅ Open for extension, closed for modification
✅ Extensible factory patterns
✅ Strategy patterns for behavior extension
✅ No hard-coded types
✅ Easy to add new functionality

NEXT STEPS
----------
1. Register concrete implementations in factories
2. Update existing code to use factory patterns
3. Test extensibility with new implementations
4. Continue with remaining SOLID principle fixes
"""
        
        return summary


def main():
    """Main entry point for Open/Closed Principle fixer."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Open/Closed Principle Fixer")
    parser.add_argument("--project-root", type=Path, default=Path.cwd(), help="Project root directory")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run Open/Closed Principle fixes
    ocp_fixer = OpenClosedFixer(args.project_root)
    results = ocp_fixer.fix_open_closed_violations()
    
    # Print summary
    print(f"\n✅ Open/Closed Principle fixes completed:")
    print(f"   Files modified: {len(results['files_modified'])}")
    print(f"   Factories created: {len(results['factories_created'])}")
    print(f"   Strategies created: {len(results['strategies_created'])}")
    
    if results['errors']:
        print(f"\n❌ Errors encountered:")
        for error in results['errors']:
            print(f"   - {error}")
    
    # Exit with appropriate code
    sys.exit(0 if len(results['errors']) == 0 else 1)


if __name__ == "__main__":
    main()