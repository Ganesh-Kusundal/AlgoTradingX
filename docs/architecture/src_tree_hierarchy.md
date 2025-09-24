# New Directory Structure Implementation Plan

This document outlines how the current codebase structure maps to the new model hierarchy design.

## Current Structure (Simplified)
```
src/
├── adapters/
├── app/
├── application/
├── config/
├── domain/
├── infrastructure/
├── presentation/
└── shared/

tests/
├── adapters/
├── domain/
├── e2e/
├── functional/
├── integration/
├── performance/
└── unit/
```

## Target Structure Mapping

### 1. Domain Layer Remapping (src/domain/)

Current:
```
src/domain/
├── entities/
│   ├── execution/
│   ├── market_data/
│   ├── portfolio/
│   ├── risk/
│   └── trading/
├── events/
│   ├── execution/
│   ├── market_data/
│   ├── portfolio/
│   ├── risk/
│   └── trading/
├── exceptions.py
├── interfaces/
│   ├── data_gateway_interface.py
│   ├── portfolio_manager_interface.py
│   ├── risk_manager_interface.py
│   ├── segregated_interfaces.py
│   ├── strategy_executor_interface.py
│   └── strategy/
├── repositories/
│   └── repository.py
├── services/
│   ├── execution/
│   ├── market_data/
│   ├── portfolio/
│   ├── risk/
│   └── trading/
├── strategies/
│   ├── execution_strategy.py
│   └── risk_strategy.py
└── value_objects/
    ├── execution/
    ├── market_data/
    ├── portfolio/
    ├── risk/
    └── trading/
```

Target:
```
src/domains/
├── market_data/
│   ├── models/
│   │   ├── symbol.py
│   │   ├── bar.py
│   │   ├── tick.py
│   │   ├── market_data_point.py
│   │   └── session_calendar.py
│   ├── services/
│   │   ├── data_aggregator.py
│   │   ├── data_validator.py
│   │   ├── session_manager.py
│   │   └── price_adjuster.py
│   ├── events/
│   │   ├── domain_events.py
│   │   └── integration_events.py
│   └── interfaces/
│       ├── bars_port.py
│       ├── ticks_port.py
│       └── symbols_port.py
├── trading/
│   ├── models/
│   │   ├── order.py
│   │   ├── fill.py
│   │   ├── trade.py
│   │   ├── execution_context.py
│   │   ├── fill_policy.py
│   │   └── latency_model.py
│   ├── services/
│   │   ├── order_state_machine.py
│   │   ├── execution_simulator.py
│   │   ├── fill_matcher.py
│   │   └── slippage_calculator.py
│   ├── events/
│   │   ├── domain_events.py
│   │   └── integration_events.py
│   └── interfaces/
│       ├── orders_port.py
│       ├── fills_port.py
│       └── positions_port.py
├── portfolio/
│   ├── models/
│   │   ├── portfolio.py
│   │   ├── position.py
│   │   ├── account.py
│   │   ├── performance.py
│   │   ├── realization_policy.py
│   │   └── margin_calculation.py
│   ├── services/
│   │   ├── portfolio_validator.py
│   │   ├── pnl_calculator.py
│   │   ├── performance_analyzer.py
│   │   ├── position_reconciler.py
│   │   └── margin_manager.py
│   ├── events/
│   │   ├── domain_events.py
│   │   └── integration_events.py
│   └── interfaces/
│       ├── portfolio_repository.py
│       ├── account_gateway.py
│       └── performance_store.py
├── risk/
│   ├── models/
│   │   ├── risk_profile.py
│   │   ├── risk_limit.py
│   │   ├── risk_decision.py
│   │   ├── exposure_calculation.py
│   │   ├── var_calculation.py
│   │   ├── circuit_breaker.py
│   │   └── stress_test.py
│   ├── services/
│   │   ├── risk_guard.py
│   │   ├── limit_enforcer.py
│   │   ├── exposure_monitor.py
│   │   ├── var_calculator.py
│   │   └── breach_handler.py
│   ├── events/
│   │   ├── domain_events.py
│   │   └── integration_events.py
│   └── interfaces/
│       ├── risk_guard_port.py
│       ├── risk_metrics_port.py
│       └── risk_config_port.py
└── strategy/
    ├── models/
    │   ├── strategy.py
    │   ├── trading_signal.py
    │   ├── strategy_config.py
    │   ├── signal_budget.py
    │   ├── backpressure.py
    │   └── cutoff_rules.py
    ├── services/
    │   ├── strategy_orchestrator.py
    │   ├── signal_validator.py
    │   ├── backtest_coordinator.py
    │   ├── strategy_scheduler.py
    │   └── signal_rate_limiter.py
    ├── events/
    │   ├── domain_events.py
    │   └── integration_events.py
    └── interfaces/
        ├── strategy_interface.py
        ├── signal_sink.py
        └── backtest_runner.py
```

### 2. Shared Layer Remapping (src/shared/)

Current:
```
src/shared/
├── events/
│   └── domain_event.py
├── interfaces/
│   └── repository.py
└── __init__.py
```

Target:
```
src/shared/
├── value_objects/
│   ├── money.py
│   ├── price.py
│   ├── quantity.py
│   ├── percentage.py
│   ├── timestamp.py
│   ├── identifiers.py
│   └── order_draft.py
├── enums/
│   ├── trading_enums.py
│   ├── market_enums.py
│   └── risk_enums.py
├── events/
│   ├── event_envelope.py
│   ├── base_events.py
│   ├── event_metadata.py
│   └── system_events.py
├── exceptions/
│   ├── domain_exceptions.py
│   ├── validation_exceptions.py
│   └── infrastructure_exceptions.py
└── policies/
    ├── precision_policy.py
    ├── time_policy.py
    └── validation_policy.py
```

### 3. Application Layer Remapping (src/application/)

Current:
```
src/application/
├── ports/
│   ├── broker_port.py
│   ├── broker_service.py
│   ├── configuration_port.py
│   ├── data/
│   ├── event_bus_port.py
│   ├── market_data_port.py
│   ├── market_data_repository.py
│   ├── market_data_service.py
│   ├── monitoring_port.py
│   ├── notification_service.py
│   ├── order_repository.py
│   ├── portfolio/
│   ├── risk_management_port.py
│   ├── scanning/
│   ├── storage_port.py
│   ├── strategy/
│   └── strategy_registry_port.py
├── services/
│   ├── backtest.py
│   ├── backtesting/
│   ├── components/
│   ├── engine.py
│   ├── event_driven_backtester.py
│   ├── history.py
│   ├── live_sim.py
│   ├── live_strategy_integrator.py
│   ├── market_data/
│   ├── market_data_service.py
│   ├── query_builder.py
│   ├── query_objects.py
│   ├── scanning/
│   ├── simulator.py
│   ├── strategy/
│   └── strategy_integration.py
└── use_cases/
```

Target:
```
src/application/
├── use_cases/
│   ├── market_data/
│   │   ├── load_historical_bars.py
│   │   ├── stream_live_data.py
│   │   └── validate_market_data.py
│   ├── trading/
│   │   ├── place_order.py
│   │   ├── cancel_order.py
│   │   ├── process_fills.py
│   │   └── reconcile_positions.py
│   ├── portfolio/
│   │   ├── update_portfolio.py
│   │   ├── calculate_pnl.py
│   │   └── rebalance_portfolio.py
│   ├── risk/
│   │   ├── authorize_order.py
│   │   ├── monitor_limits.py
│   │   ├── calculate_var.py
│   │   └── handle_breach.py
│   └── strategy/
│       ├── run_strategy_live.py
│       ├── run_backtest.py
│       ├── validate_signals.py
│       └── schedule_strategies.py
├── services/
│   ├── orchestration/
│   │   ├── trading_orchestrator.py
│   │   ├── backtest_orchestrator.py
│   │   └── portfolio_orchestrator.py
│   ├── integration/
│   │   ├── market_data_coordinator.py
│   │   ├── broker_coordinator.py
│   │   └── risk_coordinator.py
│   └── event_processing/
│       ├── event_dispatcher.py
│       ├── event_correlator.py
│       └── outbox_processor.py
└── ports/
    ├── inbound/
    │   ├── trading_commands.py
    │   ├── strategy_commands.py
    │   ├── risk_commands.py
    │   └── portfolio_queries.py
    └── outbound/
        ├── market_data_gateway.py
        ├── trading_gateway.py
        ├── risk_gateway.py
        ├── portfolio_gateway.py
        └── event_gateway.py
```

### 4. Infrastructure Layer Remapping (src/infrastructure/)

Current:
```
src/infrastructure/
├── adapters/
├── configuration/
├── database/
├── dependency_injection/
├── event_bus/
├── events/
├── external/
├── factories/
└── registry/
```

Target:
```
src/infrastructure/
├── adapters/
│   ├── market_data/
│   │   ├── duckdb_bars_adapter.py
│   │   ├── live_ticks_adapter.py
│   │   ├── symbols_cache_adapter.py
│   │   └── session_calendar_adapter.py
│   ├── brokers/
│   │   ├── orders_adapter.py
│   │   ├── fills_adapter.py
│   │   ├── positions_adapter.py
│   │   └── execution_simulator.py
│   ├── risk/
│   │   ├── risk_guard_impl.py
│   │   ├── var_calculator_impl.py
│   │   └── exposure_monitor_impl.py
│   ├── persistence/
│   │   ├── duckdb_repositories.py
│   │   ├── event_store_impl.py
│   │   └── outbox_table.py
│   └── external/
│       ├── notification_adapter.py
│       └── reference_data_adapter.py
├── configuration/
│   ├── settings.py
│   ├── database_config.py
│   ├── broker_config.py
│   ├── risk_config.py
│   └── time_config.py
├── events/
│   ├── event_bus.py
│   ├── outbox_publisher.py
│   ├── event_store_duckdb.py
│   ├── event_correlation.py
│   └── integration_handlers.py
├── monitoring/
│   ├── metrics_collector.py
│   ├── health_checker.py
│   ├── latency_tracker.py
│   └── alert_manager.py
└── factories/
    ├── domain_factory.py
    ├── service_factory.py
    └── adapter_factory.py
```

### 5. Presentation Layer Remapping (src/presentation/)

Current:
```
src/presentation/
├── cli/
└── dashboard/
```

Target:
```
src/presentation/
├── cli/
│   ├── commands/
│   │   ├── trading_commands.py
│   │   ├── strategy_commands.py
│   │   └── backtest_commands.py
│   └── presenters/
│       ├── trading_presenter.py
│       └── backtest_presenter.py
├── api/
│   ├── controllers/
│   │   ├── trading_controller.py
│   │   └── strategy_controller.py
│   └── serializers/
│       ├── trading_serializers.py
│       └── strategy_serializers.py
└── dashboard/
    ├── views/
    │   ├── trading_dashboard.py
    │   └── strategy_dashboard.py
    └── components/
        ├── charts.py
        └── tables.py
```

## Test Structure Alignment

The test structure should align with the new directory structure:

```
tests/
├── architecture/
│   └── test_layer_boundaries.py
├── domain/
│   ├── market_data/
│   ├── trading/
│   ├── portfolio/
│   ├── risk/
│   └── strategy/
├── application/
│   ├── use_cases/
│   ├── services/
│   └── ports/
├── infrastructure/
│   ├── adapters/
│   ├── configuration/
│   ├── events/
│   ├── monitoring/
│   └── factories/
├── presentation/
│   ├── cli/
│   ├── api/
│   └── dashboard/
├── integration/
├── e2e/
├── performance/
└── unit/
```
