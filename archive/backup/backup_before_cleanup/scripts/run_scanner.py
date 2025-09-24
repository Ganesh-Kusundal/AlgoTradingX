#!/usr/bin/env python3
"""Scanner Runner Script - Execute market scanners on trading data."""

import argparse
import logging
import sys
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

try:
    from core.registry import ScannerFactory
except ImportError:
    # Fallback to direct imports
    from scanners.volume_spike_scanner import VolumeSpikeScanner
    from scanners.support_resistance_scanner import SupportResistanceScanner

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('scanner.log')
    ]
)
logger = logging.getLogger(__name__)


class ScannerRunner:
    """Runner for executing market scanners."""

    def __init__(self):
        """Initialize scanner runner."""
        self.scanner_factory = ScannerFactory()

    def get_available_scanners(self) -> List[str]:
        """Get list of available scanners."""
        return self.scanner_factory.get_available_scanners()

    def run_volume_spike_scanner(self,
                               symbols: Optional[List[str]] = None,
                               threshold: float = 2.0,
                               scan_by_date: Optional[str] = None) -> Dict:
        """Run volume spike scanner."""
        try:
            scanner = self.scanner_factory.create_scanner('volume_spike')

            if scan_by_date:
                logger.info(f"Scanning for volume spikes on date: {scan_by_date}")
                results = scanner.scan_by_date(scan_by_date, symbols, threshold)
            else:
                logger.info("Scanning for volume spikes (recent data)")
                results = scanner.scan(symbols, threshold)

            return {
                'scanner': 'volume_spike',
                'results': results,
                'count': len(results)
            }
        except Exception as e:
            logger.error(f"Error running volume spike scanner: {e}")
            return {'scanner': 'volume_spike', 'error': str(e), 'results': []}

    def run_support_resistance_scanner(self,
                                     symbols: Optional[List[str]] = None,
                                     lookback_days: int = 20) -> Dict:
        """Run support/resistance scanner."""
        try:
            scanner = self.scanner_factory.create_scanner('support_resistance')
            logger.info("Scanning for support and resistance levels")
            results = scanner.scan(symbols, lookback_days)

            return {
                'scanner': 'support_resistance',
                'results': results,
                'count': len(results)
            }
        except Exception as e:
            logger.error(f"Error running support/resistance scanner: {e}")
            return {'scanner': 'support_resistance', 'error': str(e), 'results': []}

    def get_sample_symbols(self, count: int = 5) -> List[str]:
        """Get sample symbols for testing."""
        try:
            scanner = self.scanner_factory.create_scanner('volume_spike')
            all_symbols = scanner._get_all_symbols()
            return all_symbols[:count] if len(all_symbols) >= count else all_symbols
        except Exception as e:
            logger.error(f"Error getting sample symbols: {e}")
            return ['AXISBANK', 'HDFC', 'ADANIPORTS', 'TCS', 'INFY']

    def format_results(self, results: Dict) -> None:
        """Format and display scan results."""
        scanner_name = results.get('scanner', 'Unknown')
        count = results.get('count', 0)
        results_data = results.get('results', [])
        error = results.get('error')

        if error:
            print(f"\n❌ {scanner_name.upper()} SCANNER - ERROR")
            print(f"Error: {error}")
            return

        print(f"\n📊 {scanner_name.upper()} SCANNER RESULTS")
        print(f"Found {count} results")
        print("-" * 50)

        if scanner_name == 'volume_spike':
            for result in results_data:
                symbol = result.get('symbol', 'Unknown')
                spikes = result.get('spikes', [])
                print(f"\n📈 {symbol}")
                for spike in spikes[:5]:  # Show top 5 spikes
                    timestamp = spike.get('timestamp', 'Unknown')
                    volume_ratio = spike.get('volume_ratio', 0)
                    volume = spike.get('volume', 0)
                    close = spike.get('close', 0)
                    print(f"  • {timestamp}: Volume Ratio: {volume_ratio:.2f}, Volume: {volume}, Close: {close}")

        elif scanner_name == 'support_resistance':
            for result in results_data:
                symbol = result.get('symbol', 'Unknown')
                support_levels = result.get('support_levels', [])
                resistance_levels = result.get('resistance_levels', [])
                print(f"\n🏗️  {symbol}")
                if support_levels:
                    print(f"  Support Levels: {', '.join([f'{level:.2f}' for level in support_levels])}")
                if resistance_levels:
                    print(f"  Resistance Levels: {', '.join([f'{level:.2f}' for level in resistance_levels])}")

        if count == 0:
            print("No significant patterns found.")

    def run_scanner(self, scanner_type: str, **kwargs) -> Dict:
        """Run a specific scanner."""
        if scanner_type == 'volume_spike':
            return self.run_volume_spike_scanner(**kwargs)
        elif scanner_type == 'support_resistance':
            return self.run_support_resistance_scanner(**kwargs)
        else:
            return {'scanner': scanner_type, 'error': f'Unknown scanner type: {scanner_type}', 'results': []}


def main():
    """Main function to run scanners."""
    parser = argparse.ArgumentParser(description='Run market scanners on trading data')

    # Scanner type
    parser.add_argument('scanner',
                       choices=['volume_spike', 'support_resistance', 'all'],
                       help='Type of scanner to run')

    # Scanner options
    parser.add_argument('--symbols',
                       nargs='+',
                       help='Specific symbols to scan (default: sample symbols)')

    # Volume spike options
    parser.add_argument('--threshold',
                       type=float,
                       default=2.0,
                       help='Volume spike threshold (default: 2.0)')

    parser.add_argument('--date',
                       help='Scan by specific date (YYYY-MM-DD format)')

    # Support/resistance options
    parser.add_argument('--lookback-days',
                       type=int,
                       default=20,
                       help='Lookback days for support/resistance (default: 20)')

    # Other options
    parser.add_argument('--sample-symbols',
                       type=int,
                       default=5,
                       help='Number of sample symbols to use if none specified (default: 5)')

    parser.add_argument('--verbose', '-v',
                       action='store_true',
                       help='Enable verbose logging')

    args = parser.parse_args()

    # Configure logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Initialize runner
    runner = ScannerRunner()

    print("🚀 Starting Market Scanner")
    print("=" * 50)

    # Get symbols
    symbols = args.symbols
    if not symbols:
        symbols = runner.get_sample_symbols(args.sample_symbols)
        print(f"Using sample symbols: {', '.join(symbols)}")

    # Run scanners
    if args.scanner == 'all':
        scanners_to_run = ['volume_spike', 'support_resistance']
    else:
        scanners_to_run = [args.scanner]

    for scanner_type in scanners_to_run:
        print(f"\n🔍 Running {scanner_type} scanner...")

        if scanner_type == 'volume_spike':
            kwargs = {
                'symbols': symbols,
                'threshold': args.threshold,
                'scan_by_date': args.date
            }
        elif scanner_type == 'support_resistance':
            kwargs = {
                'symbols': symbols,
                'lookback_days': args.lookback_days
            }

        results = runner.run_scanner(scanner_type, **kwargs)
        runner.format_results(results)

    print("\n✅ Scanner execution completed!")
    print(f"Log file: {os.path.abspath('scanner.log')}")


if __name__ == '__main__':
    main()
