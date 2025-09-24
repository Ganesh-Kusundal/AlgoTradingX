#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scanner CLI Entry Points

Click CLI commands for scanner operations.
"""

import click
from typing import List, Optional
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from src.presentation.cli.commands.scanner_commands import ScannerCommandsCLI
from src.infrastructure.dependency_injection.container import get_container

@click.group()
def scanners():
    """Market scanner commands."""
    pass

@scanners.command()
def list():
    """List all available scanners."""
    try:
        container = get_container()
        scanner_commands = ScannerCommandsCLI(
            container.get_scanner_app_service(),
            container.get_scanner_registry_port()
        )
        scanner_commands.list_scanners()
    except Exception as e:
        click.echo(f"Error: {e}")
        sys.exit(1)

@scanners.command()
@click.argument('scanner_type')
@click.option('--symbols', '-s', multiple=True, help='Symbols to scan (can specify multiple times)')
@click.option('--date', '-d', help='Scan date (YYYY-MM-DD, defaults to today)')
@click.option('--volume-threshold', '-v', type=float, help='Volume spike threshold (e.g., 2.0 for 2x average)')
@click.option('--min-price', type=float, help='Minimum price filter')
@click.option('--max-price', type=float, help='Maximum price filter')
@click.option('--max-results', '-m', default=50, help='Maximum results to return')
@click.option('--all-symbols', '-a', is_flag=True, help='Scan all available symbols')
def scan(scanner_type: str, symbols: List[str], date: str, volume_threshold: float,
         min_price: float, max_price: float, max_results: int, all_symbols: bool):
    """Run a single scanner on specified symbols."""
    try:
        # If --all-symbols is specified, we'll need to get all symbols from market data
        # For now, require explicit symbols
        if not symbols and not all_symbols:
            click.echo("Error: Must specify symbols or use --all-symbols flag")
            click.echo("Example: scanners scan volume_spike --symbols RELIANCE --symbols TCS")
            sys.exit(1)
            
        # Convert tuple to list
        symbol_list = list(symbols) if symbols else []
        
        # If all_symbols is specified, we would get all symbols from market data
        # For now, we'll proceed with the provided symbols
        
        container = get_container()
        scanner_commands = ScannerCommandsCLI(
            container.get_scanner_app_service(),
            container.get_scanner_registry_port()
        )
        
        success = scanner_commands.run_single_scan(
            scanner_type=scanner_type,
            symbols=symbol_list,
            scan_date=date,
            volume_threshold=volume_threshold,
            price_min=min_price,
            price_max=max_price,
            max_results=max_results
        )
        
        if not success:
            sys.exit(1)
            
    except Exception as e:
        click.echo(f"Error: {e}")
        sys.exit(1)

@scanners.command()
@click.option('--scanners', '-t', multiple=True, help='Scanners to run (can specify multiple times)')
@click.option('--symbols', '-s', multiple=True, help='Symbols to scan (can specify multiple times)')
@click.option('--date', '-d', help='Scan date (YYYY-MM-DD, defaults to today)')
@click.option('--max-results', '-m', default=50, help='Maximum consolidated results to return')
@click.option('--all-symbols', '-a', is_flag=True, help='Scan all available symbols')
def multi_scan(scanners: List[str], symbols: List[str], date: str, max_results: int, all_symbols: bool):
    """Run multiple scanners on specified symbols."""
    try:
        if not scanners:
            click.echo("Error: Must specify at least one scanner")
            click.echo("Example: scanners multi-scan --scanners volume_spike --scanners support_resistance --symbols RELIANCE")
            sys.exit(1)
            
        if not symbols and not all_symbols:
            click.echo("Error: Must specify symbols or use --all-symbols flag")
            sys.exit(1)
            
        # Convert tuples to lists
        scanner_list = list(scanners)
        symbol_list = list(symbols) if symbols else []
        
        container = get_container()
        scanner_commands = ScannerCommandsCLI(
            container.get_scanner_app_service(),
            container.get_scanner_registry_port()
        )
        
        success = scanner_commands.run_multi_scanner_scan(
            scanner_types=scanner_list,
            symbols=symbol_list,
            scan_date=date,
            max_results=max_results
        )
        
        if not success:
            sys.exit(1)
            
    except Exception as e:
        click.echo(f"Error: {e}")
        sys.exit(1)

@scanners.command()
@click.option('--symbols', '-s', multiple=True, help='Specific symbols to analyze')
def overview(symbols: List[str]):
    """Get comprehensive market overview."""
    try:
        symbol_list = list(symbols) if symbols else []
        
        container = get_container()
        scanner_commands = ScannerCommandsCLI(
            container.get_scanner_app_service(),
            container.get_scanner_registry_port()
        )
        
        success = scanner_commands.get_market_overview(symbol_list)
        
        if not success:
            sys.exit(1)
            
    except Exception as e:
        click.echo(f"Error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    scanners()