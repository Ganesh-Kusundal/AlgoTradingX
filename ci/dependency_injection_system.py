#!/usr/bin/env python3
"""
Dependency Injection System
Implements proper dependency injection to fix DIP violations
"""

import os
import sys
import ast
import shutil
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional, Any, Type, TypeVar, Callable
import logging
from datetime import datetime
from abc import ABC, abstractmethod
from dataclasses import dataclass

logger = logging.getLogger(__name__)

T = TypeVar('T')


class DependencyContainer:
    """Dependency injection container."""
    
    def __init__(self):
        self._services: Dict[Type, Any] = {}
        self._factories: Dict[Type, Callable] = {}
        self._singletons: Dict[Type, Any] = {}
    
    def register_singleton(self, interface: Type, implementation: Type) -> None:
        """Register singleton service."""
        self._services[interface] = implementation
        logger.info(f"Registered singleton: {interface.__name__} -> {implementation.__name__}")
    
    def register_factory(self, interface: Type, factory: Callable) -> None:
        """Register factory for service."""
        self._factories[interface] = factory
        logger.info(f"Registered factory: {interface.__name__}")
    
    def get(self, interface: Type[T]) -> T:
        """Get service instance."""
        # Check if already instantiated singleton
        if interface in self._singletons:
            return self._singletons[interface]
        
        # Check if we have a factory
        if interface in self._factories:
            instance = self._factories[interface]()
            self._singletons[interface] = instance
            return instance
        
        # Check if we have a registered implementation
        if interface in self._services:
            implementation = self._services[interface]
            instance = implementation()
            self._singletons[interface] = instance
            return instance
        
        raise ValueError(f"No registration found for {interface.__name__}")
    
    def create_instance(self, interface: Type[T], **kwargs) -> T:
        """Create new instance (not singleton)."""
        if interface in self._factories:
            return self._factories[interface](**kwargs)
        
        if interface in self._services:
            implementation = self._services[interface]
            return implementation(**kwargs)
        
        raise ValueError(f"No registration found for {interface.__name__}")


class DependencyInjectionSystem:
    """Implements dependency injection system to fix DIP violations."""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.src_dir = project_root / "src"
        self.backup_dir = project_root / "archive" / "di_backup"
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Dependency injection container
        self.container = DependencyContainer()
        
        # Files that need dependency injection
        self.target_files = [
            "src/infrastructure/adapters/unified_engine.py",
            "src/application/services/event_driven_backtester.py",
            "src/domain/services/trading/strategy_integration.py",
            "src/infrastructure/adapters/unified_data_gateway.py"
        ]
    
    def implement_dependency_injection(self) -> Dict[str, Any]:
        """Implement dependency injection across the codebase."""
        logger.info("💉 Starting dependency injection implementation...")
        
        results = {
            "timestamp": datetime.now().isoformat(),
            "files_modified": [],
            "interfaces_created": [],
            "containers_created": [],
            "errors": []
        }
        
        try:
            # Create dependency injection interfaces
            logger.info("🔌 Creating dependency injection interfaces...")
            self._create_di_interfaces(results)
            
            # Create dependency container
            logger.info("📦 Creating dependency container...")
            self._create_dependency_container(results)
            
            # Modify files to use dependency injection
            logger.info("🔧 Modifying files to use dependency injection...")
            for file_path in self.target_files:
                try:
                    self._modify_file_for_di(file_path, results)
                except Exception as e:
                    logger.error(f"❌ Failed to modify {file_path}: {str(e)}")
                    results["errors"].append(f"Failed to modify {file_path}: {str(e)}")
            
            # Generate DI report
            self._generate_di_report(results)
            
            logger.info("✅ Dependency injection implementation completed")
            
        except Exception as e:
            logger.error(f"❌ Dependency injection implementation failed: {str(e)}")
            results["errors"].append(str(e))
        
        return results
    
    def _create_di_interfaces(self, results: Dict[str, Any]):
        """Create dependency injection interfaces."""
        
        # Data Gateway Interface
        data_gateway_interface = '''#!/usr/bin/env python3
"""
Data Gateway Interface - Dependency Injection
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from src.domain.value_objects.market_data.symbol import Symbol as TradingSymbol
from src.domain.value_objects.execution.timestamp import Timestamp

class IDataGateway(ABC):
    """Interface for data gateway implementations."""
    
    @abstractmethod
    def get_market_data(self, symbol: TradingSymbol, start_time: Timestamp, end_time: Timestamp) -> List[Dict[str, Any]]:
        """Get market data for symbol."""
        pass
    
    @abstractmethod
    def save_market_data(self, data: List[Dict[str, Any]]) -> None:
        """Save market data."""
        pass
    
    @abstractmethod
    def is_connected(self) -> bool:
        """Check if data gateway is connected."""
        pass
'''
        
        # Portfolio Manager Interface
        portfolio_manager_interface = '''#!/usr/bin/env python3
"""
Portfolio Manager Interface - Dependency Injection
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List
from src.domain.value_objects.portfolio.money import Money
from src.domain.value_objects.market_data.symbol import Symbol as TradingSymbol

class IPortfolioManager(ABC):
    """Interface for portfolio manager implementations."""
    
    @abstractmethod
    def get_cash_balance(self) -> Money:
        """Get current cash balance."""
        pass
    
    @abstractmethod
    def update_position(self, symbol: TradingSymbol, quantity: int, price: float) -> None:
        """Update position for symbol."""
        pass
    
    @abstractmethod
    def get_portfolio_value(self) -> Money:
        """Get total portfolio value."""
        pass
    
    @abstractmethod
    def get_positions(self) -> Dict[str, Any]:
        """Get all positions."""
        pass
'''
        
        # Strategy Executor Interface
        strategy_executor_interface = '''#!/usr/bin/env python3
"""
Strategy Executor Interface - Dependency Injection
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
from src.domain.services.trading.strategy_base import BaseStrategy, Signal

class IStrategyExecutor(ABC):
    """Interface for strategy executor implementations."""
    
    @abstractmethod
    def execute_strategy(self, strategy: BaseStrategy, market_data: Dict[str, Any]) -> List[Signal]:
        """Execute strategy with market data."""
        pass
    
    @abstractmethod
    def add_strategy(self, strategy: BaseStrategy) -> None:
        """Add strategy to executor."""
        pass
    
    @abstractmethod
    def remove_strategy(self, strategy: BaseStrategy) -> None:
        """Remove strategy from executor."""
        pass
'''
        
        # Risk Manager Interface
        risk_manager_interface = '''#!/usr/bin/env python3
"""
Risk Manager Interface - Dependency Injection
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List
from src.domain.value_objects.market_data.symbol import Symbol as TradingSymbol

class IRiskManager(ABC):
    """Interface for risk manager implementations."""
    
    @abstractmethod
    def check_risk_limits(self, symbol: TradingSymbol, quantity: int, price: float) -> bool:
        """Check if trade violates risk limits."""
        pass
    
    @abstractmethod
    def calculate_position_size(self, symbol: TradingSymbol, price: float) -> int:
        """Calculate appropriate position size."""
        pass
    
    @abstractmethod
    def get_risk_metrics(self) -> Dict[str, Any]:
        """Get current risk metrics."""
        pass
'''
        
        # Create interface files
        interfaces = {
            "src/domain/interfaces/data_gateway_interface.py": data_gateway_interface,
            "src/domain/interfaces/portfolio_manager_interface.py": portfolio_manager_interface,
            "src/domain/interfaces/strategy_executor_interface.py": strategy_executor_interface,
            "src/domain/interfaces/risk_manager_interface.py": risk_manager_interface
        }
        
        for file_path, content in interfaces.items():
            full_path = self.project_root / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(full_path, 'w') as f:
                f.write(content)
            
            results["interfaces_created"].append(file_path)
            logger.info(f"✅ Created interface: {file_path}")
    
    def _create_dependency_container(self, results: Dict[str, Any]):
        """Create dependency injection container."""
        
        container_content = '''#!/usr/bin/env python3
"""
Dependency Injection Container
Manages dependencies and provides dependency injection
"""

from typing import Dict, Type, Any, Callable, Optional
import logging

logger = logging.getLogger(__name__)


class DependencyContainer:
    """Dependency injection container."""
    
    def __init__(self):
        self._services: Dict[Type, Any] = {}
        self._factories: Dict[Type, Callable] = {}
        self._singletons: Dict[Type, Any] = {}
    
    def register_singleton(self, interface: Type, implementation: Type) -> None:
        """Register singleton service."""
        self._services[interface] = implementation
        logger.info(f"Registered singleton: {interface.__name__} -> {implementation.__name__}")
    
    def register_factory(self, interface: Type, factory: Callable) -> None:
        """Register factory for service."""
        self._factories[interface] = factory
        logger.info(f"Registered factory: {interface.__name__}")
    
    def get(self, interface: Type[T]) -> T:
        """Get service instance."""
        # Check if already instantiated singleton
        if interface in self._singletons:
            return self._singletons[interface]
        
        # Check if we have a factory
        if interface in self._factories:
            instance = self._factories[interface]()
            self._singletons[interface] = instance
            return instance
        
        # Check if we have a registered implementation
        if interface in self._services:
            implementation = self._services[interface]
            instance = implementation()
            self._singletons[interface] = instance
            return instance
        
        raise ValueError(f"No registration found for {interface.__name__}")
    
    def create_instance(self, interface: Type[T], **kwargs) -> T:
        """Create new instance (not singleton)."""
        if interface in self._factories:
            return self._factories[interface](**kwargs)
        
        if interface in self._services:
            implementation = self._services[interface]
            return implementation(**kwargs)
        
        raise ValueError(f"No registration found for {interface.__name__}")


# Global container instance
container = DependencyContainer()
'''
        
        container_path = self.project_root / "src" / "infrastructure" / "dependency_injection" / "container.py"
        container_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(container_path, 'w') as f:
            f.write(container_content)
        
        results["containers_created"].append(str(container_path))
        logger.info(f"✅ Created dependency container: {container_path}")
    
    def _modify_file_for_di(self, file_path: str, results: Dict[str, Any]):
        """Modify file to use dependency injection."""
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
        
        # Modify content for dependency injection
        modified_content = self._inject_dependencies(content, file_path)
        
        # Write modified content
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(modified_content)
        
        results["files_modified"].append(file_path)
        logger.info(f"✅ Modified file for DI: {file_path}")
    
    def _inject_dependencies(self, content: str, file_path: str) -> str:
        """Inject dependencies into file content."""
        lines = content.split('\n')
        modified_lines = []
        
        # Add DI imports
        di_imports = [
            "from src.infrastructure.dependency_injection.container import container",
            "from src.domain.interfaces.data_gateway_interface import IDataGateway",
            "from src.domain.interfaces.portfolio_manager_interface import IPortfolioManager",
            "from src.domain.interfaces.strategy_executor_interface import IStrategyExecutor",
            "from src.domain.interfaces.risk_manager_interface import IRiskManager"
        ]
        
        # Find where to insert imports
        import_end = 0
        for i, line in enumerate(lines):
            if line.strip().startswith('import ') or line.strip().startswith('from '):
                import_end = i + 1
            elif line.strip() and not line.strip().startswith('#'):
                break
        
        # Insert DI imports
        for di_import in di_imports:
            if di_import not in content:
                lines.insert(import_end, di_import)
                import_end += 1
        
        # Modify class constructors to use DI
        modified_content = '\n'.join(lines)
        
        # Replace direct instantiation with DI
        replacements = {
            'DuckDBDataGateway(': 'container.get(IDataGateway)',
            'Portfolio(': 'container.get(IPortfolioManager)',
            'OrderStateMachine(': 'container.get(IStrategyExecutor)',
            'RiskManager(': 'container.get(IRiskManager)'
        }
        
        for old, new in replacements.items():
            modified_content = modified_content.replace(old, new)
        
        return modified_content
    
    def _generate_di_report(self, results: Dict[str, Any]):
        """Generate dependency injection report."""
        logger.info("📊 Generating dependency injection report...")
        
        # Save detailed report
        report_file = self.project_root / "reports" / f"dependency_injection_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        report_file.parent.mkdir(exist_ok=True)
        
        with open(report_file, 'w') as f:
            import json
            json.dump(results, f, indent=2)
        
        # Save text summary
        summary_file = self.project_root / "reports" / f"dependency_injection_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(summary_file, 'w') as f:
            f.write(self._generate_text_summary(results))
        
        logger.info(f"📄 Dependency injection report saved to {report_file}")
        logger.info(f"📄 Summary saved to {summary_file}")
    
    def _generate_text_summary(self, results: Dict[str, Any]) -> str:
        """Generate human-readable text summary."""
        summary = f"""
DEPENDENCY INJECTION IMPLEMENTATION REPORT
=========================================
Timestamp: {results['timestamp']}

SUMMARY
-------
Files Modified: {len(results['files_modified'])}
Interfaces Created: {len(results['interfaces_created'])}
Containers Created: {len(results['containers_created'])}

FILES MODIFIED
--------------
{chr(10).join(f"- {file}" for file in results['files_modified'])}

INTERFACES CREATED
------------------
{chr(10).join(f"- {interface}" for interface in results['interfaces_created'])}

CONTAINERS CREATED
------------------
{chr(10).join(f"- {container}" for container in results['containers_created'])}

DEPENDENCY INJECTION BENEFITS
-----------------------------
✅ Dependency Inversion Principle compliance
✅ Improved testability with mock dependencies
✅ Better separation of concerns
✅ Easier configuration and setup
✅ Reduced coupling between components

NEXT STEPS
----------
1. Register concrete implementations in container
2. Update tests to use dependency injection
3. Verify all components work with DI
4. Continue with remaining SOLID principle fixes
"""
        
        return summary


def main():
    """Main entry point for dependency injection system."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Dependency Injection System")
    parser.add_argument("--project-root", type=Path, default=Path.cwd(), help="Project root directory")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run dependency injection implementation
    di_system = DependencyInjectionSystem(args.project_root)
    results = di_system.implement_dependency_injection()
    
    # Print summary
    print(f"\n✅ Dependency injection implementation completed:")
    print(f"   Files modified: {len(results['files_modified'])}")
    print(f"   Interfaces created: {len(results['interfaces_created'])}")
    print(f"   Containers created: {len(results['containers_created'])}")
    
    if results['errors']:
        print(f"\n❌ Errors encountered:")
        for error in results['errors']:
            print(f"   - {error}")
    
    # Exit with appropriate code
    sys.exit(0 if len(results['errors']) == 0 else 1)


if __name__ == "__main__":
    main()