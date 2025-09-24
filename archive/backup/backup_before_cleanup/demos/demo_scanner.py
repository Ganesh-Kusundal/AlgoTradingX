#!/usr/bin/env python3
"""Scanner Demo Script - Show how to use the market scanners."""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from core.registry import ScannerFactory

def demo_scanner_usage():
    """Demonstrate scanner usage."""
    print("🚀 ALGOTRADING SCANNER SYSTEM DEMO")
    print("=" * 50)

    # Initialize scanner factory
    factory = ScannerFactory()

    # Show available scanners
    print("\n📊 AVAILABLE SCANNERS:")
    scanners = factory.get_available_scanners()
    for scanner in scanners:
        config = factory.get_scanner_config(scanner)
        print(f"  • {scanner}: {config}")

    # Show available symbols
    print("\n📈 SAMPLE SYMBOLS AVAILABLE:")
    try:
        volume_scanner = factory.create_scanner('volume_spike')
        symbols = volume_scanner._get_all_symbols()
        print(f"  Total symbols: {len(symbols)}")
        print(f"  Sample symbols: {', '.join(symbols[:10])}")
    except Exception as e:
        print(f"  Error getting symbols: {e}")

    # Show usage examples
    print("\n💡 USAGE EXAMPLES:")
    print("  python3 run_scanner.py volume_spike --sample-symbols 5 --threshold 1.5")
    print("  python3 run_scanner.py support_resistance --symbols TCS INFY --lookback-days 15")
    print("  python3 run_scanner.py volume_spike --date 2024-01-15 --symbols AXISBANK HDFC")
    print("  python3 run_scanner.py all --sample-symbols 3")

    # Show command line help
    print("\n🔍 COMMAND LINE HELP:")
    print("  python3 run_scanner.py --help")

    print("\n✅ Demo completed! Ready to scan market data!")

if __name__ == '__main__':
    demo_scanner_usage()
