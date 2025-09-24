#!/usr/bin/env python3
"""
Domain Migration Plan

Systematic plan to move business logic from core/ to proper domain locations.
"""

def create_domain_migration_plan():
    """Create a systematic plan to populate domain bounded contexts."""
    
    # Map core files to their proper domain locations
    migrations = {
        # TRADING DOMAIN
        'trading': {
            'entities': [
                ('src/core/order_state_machine.py', 'src/domain/bounded_contexts/trading/entities/order_state_machine.py'),
                ('src/core/execution.py', 'src/domain/bounded_contexts/trading/entities/execution.py'),
            ],
            'services': [
                ('src/core/trading_engine.py', 'src/domain/bounded_contexts/trading/services/trading_service.py'),
                ('src/core/execution_service.py', 'src/domain/bounded_contexts/trading/services/execution_service.py'),
                ('src/core/strategy.py', 'src/domain/bounded_contexts/trading/services/strategy_service.py'),
                ('src/core/strategy_base.py', 'src/domain/bounded_contexts/trading/services/strategy_base.py'),
            ],
            'value_objects': [
                # Trading-specific value objects can be added here
            ]
        },
        
        # PORTFOLIO DOMAIN  
        'portfolio': {
            'entities': [
                ('src/core/portfolio.py', 'src/domain/bounded_contexts/portfolio/entities/simple_portfolio.py'),
                ('src/core/portfolio_separated.py', 'src/domain/bounded_contexts/portfolio/entities/advanced_portfolio.py'),
                ('src/core/production_portfolio.py', 'src/domain/bounded_contexts/portfolio/entities/production_portfolio.py'),
            ],
            'services': [
                ('src/core/portfolio_manager.py', 'src/domain/bounded_contexts/portfolio/services/portfolio_manager.py'),
            ]
        },
        
        # RISK DOMAIN
        'risk': {
            'entities': [
                ('src/core/risk.py', 'src/domain/bounded_contexts/risk/entities/risk_calculator.py'),
            ],
            'services': [
                ('src/core/risk_management.py', 'src/domain/bounded_contexts/risk/services/risk_management_service.py'),
                ('src/core/risk_manager.py', 'src/domain/bounded_contexts/risk/services/risk_manager.py'),
                ('src/core/risk_integration.py', 'src/domain/bounded_contexts/risk/services/risk_integration_service.py'),
            ]
        },
        
        # MARKET DATA DOMAIN
        'market_data': {
            'entities': [
                ('src/core/market_data_fetcher.py', 'src/domain/bounded_contexts/market_data/entities/market_data_fetcher.py'),
            ],
            'services': [
                ('src/core/market_data_streamer.py', 'src/domain/bounded_contexts/market_data/services/market_data_streamer.py'),
                ('src/core/data_handler.py', 'src/domain/bounded_contexts/market_data/services/data_handler.py'),
                ('src/core/data_loader.py', 'src/domain/bounded_contexts/market_data/services/data_loader.py'),
                ('src/core/data_cleaner.py', 'src/domain/bounded_contexts/market_data/services/data_cleaner.py'),
            ],
            'value_objects': [
                ('src/core/query_objects.py', 'src/domain/bounded_contexts/market_data/value_objects/query_objects.py'),
            ]
        },
        
        # EXECUTION DOMAIN
        'execution': {
            'services': [
                ('src/core/event_engine.py', 'src/domain/bounded_contexts/execution/services/event_engine.py'),
                ('src/core/event_driven_backtester.py', 'src/domain/bounded_contexts/execution/services/backtester.py'),
            ],
            'value_objects': [
                ('src/core/event.py', 'src/domain/bounded_contexts/execution/value_objects/event.py'),
                ('src/core/domain_events.py', 'src/domain/bounded_contexts/execution/value_objects/domain_events.py'),
            ]
        }
    }
    
    # Files that should move to application layer (use cases/services)
    application_migrations = [
        ('src/core/unified_engine.py', 'src/application/use_cases/unified_trading_use_case.py'),
        ('src/core/unified_data_gateway.py', 'src/application/services/data_gateway_service.py'),
        ('src/core/unified_strategy_interface.py', 'src/application/services/strategy_interface_service.py'),
        ('src/core/scanner_app.py', 'src/application/use_cases/scanner_use_case.py'),
        ('src/core/strategy_integration.py', 'src/application/services/strategy_integration_service.py'),
        ('src/core/strategy_manager.py', 'src/application/services/strategy_manager_service.py'),
    ]
    
    # Files that should move to shared utilities
    shared_migrations = [
        ('src/core/financial.py', 'src/shared/financial_utils.py'),
        ('src/core/validation.py', 'src/shared/validation_utils.py'),
        ('src/core/observability.py', 'src/shared/observability_utils.py'),
        ('src/core/history.py', 'src/shared/history_utils.py'),
        ('src/core/ml_selector.py', 'src/shared/ml_utils.py'),
    ]
    
    return migrations, application_migrations, shared_migrations


def print_migration_plan():
    """Print the domain migration plan."""
    domain_migrations, app_migrations, shared_migrations = create_domain_migration_plan()
    
    print("🏗️  Domain Migration Plan - Moving Business Logic from Core")
    print("=" * 70)
    
    print("\n📦 DOMAIN BOUNDED CONTEXTS")
    print("-" * 40)
    
    for domain, categories in domain_migrations.items():
        print(f"\n🎯 {domain.upper()} DOMAIN:")
        
        for category, files in categories.items():
            if files:
                print(f"  📁 {category}/")
                for source, target in files:
                    print(f"    📄 {source} → {target}")
    
    print(f"\n⚡ APPLICATION LAYER MIGRATIONS")
    print("-" * 40)
    for source, target in app_migrations:
        print(f"  📄 {source} → {target}")
    
    print(f"\n🔧 SHARED UTILITIES MIGRATIONS") 
    print("-" * 40)
    for source, target in shared_migrations:
        print(f"  📄 {source} → {target}")
    
    # Calculate impact
    total_domain_files = sum(len(files) for categories in domain_migrations.values() for files in categories.values())
    total_files = total_domain_files + len(app_migrations) + len(shared_migrations)
    
    print(f"\n📊 MIGRATION IMPACT")
    print("-" * 30)
    print(f"Domain files to migrate: {total_domain_files}")
    print(f"Application files to migrate: {len(app_migrations)}")
    print(f"Shared files to migrate: {len(shared_migrations)}")
    print(f"Total files to migrate: {total_files}")
    
    print(f"\n✅ EXECUTION STRATEGY")
    print("-" * 30)
    print("1. Start with smallest domain (execution)")
    print("2. Move to trading domain (core business logic)")
    print("3. Handle portfolio and risk domains")
    print("4. Finish with market_data domain")
    print("5. Move application services")
    print("6. Move shared utilities")
    print("7. Update all imports systematically")


if __name__ == "__main__":
    print_migration_plan()