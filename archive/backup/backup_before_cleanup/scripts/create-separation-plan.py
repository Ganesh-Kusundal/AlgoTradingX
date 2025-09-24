#!/usr/bin/env python3
"""
Practical Clean Architecture Separation Plan

Creates a focused, actionable plan for the most critical architectural separations.
"""

def create_focused_separation_plan():
    """Create a focused separation plan for the most critical issues."""
    
    # Phase 1: Critical Architectural Violations (Immediate)
    phase1_moves = [
        # Already done - ports moved to application/ports
        
        # Move exceptions to domain layer
        {
            'from': 'src/core/exceptions.py',
            'to': 'src/domain/exceptions.py',
            'reason': 'Domain exceptions belong in domain layer',
            'priority': 1
        }
    ]
    
    # Phase 2: Service Layer Cleanup (High Priority)
    phase2_moves = [
        # Create proper use cases directory
        {
            'from': 'src/core/trading_engine.py',
            'to': 'src/application/use_cases/trading_use_case.py',
            'reason': 'Trading engine is a use case, not core business logic',
            'priority': 2
        },
        {
            'from': 'src/core/event_engine.py',
            'to': 'src/application/use_cases/event_processing_use_case.py',
            'reason': 'Event processing is application orchestration',
            'priority': 2
        },
        # Consolidate market data services
        {
            'action': 'merge',
            'files': [
                'src/core/services/market_data_service.py',
                'src/application/services/market_data_service.py'
            ],
            'target': 'src/application/services/market_data_service.py',
            'reason': 'Eliminate duplicate market data services',
            'priority': 2
        }
    ]
    
    # Phase 3: Large File Decomposition (Medium Priority)
    phase3_decompositions = [
        {
            'file': 'src/core/portfolio_separated.py',
            'split_into': [
                'src/domain/bounded_contexts/portfolio/entities/portfolio.py',
                'src/domain/bounded_contexts/portfolio/services/valuation_service.py',
                'src/domain/bounded_contexts/portfolio/services/pnl_service.py',
                'src/application/services/portfolio_service.py'
            ],
            'reason': 'Split 724-line god class into focused components',
            'priority': 3
        },
        {
            'file': 'src/adapters/data/hive_market_data_adapter.py',
            'split_into': [
                'src/adapters/data/hive/session.py',
                'src/adapters/data/hive/schema.py',
                'src/adapters/data/hive/queries.py',
                'src/adapters/data/hive/reader.py',
                'src/adapters/data/hive/cache.py'
            ],
            'reason': 'Split 709-line adapter into focused modules',
            'priority': 3
        },
        {
            'file': 'src/core/order_state_machine.py',
            'split_into': [
                'src/domain/services/order_fsm/states.py',
                'src/domain/services/order_fsm/transitions.py',
                'src/domain/services/order_fsm/guards.py',
                'src/domain/services/order_fsm/actions.py'
            ],
            'reason': 'Extract explicit state machine from 533-line file',
            'priority': 3
        }
    ]
    
    # Phase 4: Entry Points and Configuration (Lower Priority)
    phase4_moves = [
        {
            'from': 'src/app/',
            'to': 'src/apps/',
            'reason': 'Rename for clarity and consistency',
            'priority': 4
        },
        {
            'action': 'consolidate',
            'files': ['src/config/constants.py', 'src/config/settings.py'],
            'target': 'src/config/settings.py',
            'reason': 'Centralize configuration management',
            'priority': 4
        }
    ]
    
    return {
        'phase1': phase1_moves,
        'phase2': phase2_moves, 
        'phase3': phase3_decompositions,
        'phase4': phase4_moves
    }


def print_separation_plan():
    """Print the focused separation plan."""
    plan = create_focused_separation_plan()
    
    print("🎯 Focused Clean Architecture Separation Plan")
    print("=" * 60)
    
    phases = [
        ("🔥 Phase 1: Critical Violations (Do First)", plan['phase1']),
        ("⚡ Phase 2: Service Layer Cleanup", plan['phase2']),
        ("📦 Phase 3: Large File Decomposition", plan['phase3']),
        ("🔧 Phase 4: Organization & Polish", plan['phase4'])
    ]
    
    for phase_name, items in phases:
        print(f"\n{phase_name}")
        print("-" * 50)
        
        for item in items:
            if 'from' in item and 'to' in item:
                print(f"  📄 MOVE: {item['from']} → {item['to']}")
            elif item.get('action') == 'merge':
                print(f"  🔄 MERGE: {' + '.join(item['files'])} → {item['target']}")
            elif item.get('action') == 'consolidate':
                print(f"  📋 CONSOLIDATE: {' + '.join(item['files'])} → {item['target']}")
            elif 'split_into' in item:
                print(f"  ✂️  SPLIT: {item['file']}")
                for target in item['split_into']:
                    print(f"      → {target}")
            
            print(f"     💡 {item['reason']}")
            print()
    
    print("📋 Execution Strategy:")
    print("-" * 30)
    print("1. Start with Phase 1 (critical violations)")
    print("2. Move to Phase 2 (service cleanup) - highest impact")
    print("3. Tackle Phase 3 (decomposition) - one file at a time")
    print("4. Finish with Phase 4 (polish)")
    print("\n✅ Each phase should be completed before moving to the next")
    print("✅ Run tests after each major change")
    print("✅ Update imports systematically")


if __name__ == "__main__":
    print_separation_plan()