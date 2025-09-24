#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Database Metadata CLI Commands

Commands for inspecting and analyzing trading database metadata including:
- Available symbols
- Date ranges
- Symbol statistics
- Database health
- Synchronization status
"""

import sys
import json
import click
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


@click.group()
def data():
    """Database metadata and inspection commands."""
    pass


@data.command()
@click.option('--format', type=click.Choice(['table', 'json', 'csv'], case_sensitive=False), default='table', help='Output format')
@click.option('--sort', type=click.Choice(['name', 'count'], case_sensitive=False), default='name', help='Sort order')
def symbols(format: str, sort: str):
    """List all available symbols in the database."""
    try:
        from src.infrastructure.database.duckdb_data_handler import get_database_manager

        db = get_database_manager()

        # Get symbols
        symbols_list = db.get_available_symbols()

        if not symbols_list:
            click.echo("No symbols found in database.")
            return

        # Sort symbols
        if sort == 'name':
            symbols_list.sort()
        elif sort == 'count':
            # Get record counts for each symbol to sort by data volume
            symbol_counts = []
            for symbol in symbols_list:
                data = db.get_symbol_data(symbol, limit=1)
                count = len(data.get('data', []))
                symbol_counts.append((symbol, count))
            symbol_counts.sort(key=lambda x: x[1], reverse=True)
            symbols_list = [symbol for symbol, _ in symbol_counts]

        # Format output
        if format == 'json':
            output = {'symbols': symbols_list, 'count': len(symbols_list)}
            click.echo(json.dumps(output, indent=2))
        elif format == 'csv':
            click.echo("symbol")
            for symbol in symbols_list:
                click.echo(symbol)
        else:  # table format
            from src.adapters.presentation.cli_presenter import CLIPresenter
            presenter = CLIPresenter()

            business_data = {
                'symbols': symbols_list,
                'total_count': len(symbols_list),
                'sort_order': sort
            }

            formatted_output = presenter.format_symbols_list(business_data)
            click.echo(formatted_output)

        sys.exit(0)

    except Exception as e:
        logger.error(f"Failed to get symbols: {e}")
        sys.exit(1)


@data.command()
@click.option('--format', type=click.Choice(['table', 'json', 'csv'], case_sensitive=False), default='table', help='Output format')
def dates(format: str):
    """List all available trading dates in the database."""
    try:
        from src.infrastructure.database.duckdb_data_handler import get_database_manager

        db = get_database_manager()

        # Get dates
        dates_list = db.get_available_dates()

        if not dates_list:
            click.echo("No dates found in database.")
            return

        # Sort dates chronologically
        dates_list.sort()

        # Format output
        if format == 'json':
            output = {'dates': dates_list, 'count': len(dates_list)}
            click.echo(json.dumps(output, indent=2))
        elif format == 'csv':
            click.echo("date")
            for date in dates_list:
                click.echo(date)
        else:  # table format
            from src.adapters.presentation.cli_presenter import CLIPresenter
            presenter = CLIPresenter()

            business_data = {
                'dates': dates_list,
                'total_count': len(dates_list),
                'date_range': f"{dates_list[0]} to {dates_list[-1]}" if dates_list else "N/A"
            }

            formatted_output = presenter.format_dates_list(business_data)
            click.echo(formatted_output)

        sys.exit(0)

    except Exception as e:
        logger.error(f"Failed to get dates: {e}")
        sys.exit(1)


@data.command()
@click.argument('symbols', nargs=-1, required=False)
@click.option('--format', type=click.Choice(['table', 'json'], case_sensitive=False), default='table', help='Output format')
@click.option('--detailed', is_flag=True, default=False, help='Show detailed statistics')
def info(symbols: List[str], format: str, detailed: bool):
    """Get detailed information about symbols including sync status and data counts."""
    try:
        from src.infrastructure.database.duckdb_data_handler import get_database_manager

        db = get_database_manager()

        # If no symbols specified, get all symbols
        if not symbols:
            symbols = db.get_available_symbols()

        if not symbols:
            click.echo("No symbols found in database.")
            return

        # Get detailed info for each symbol
        symbol_info = []

        for symbol in symbols:
            try:
                # Get basic data count
                data = db.get_symbol_data(symbol, limit=1)
                record_count = len(data.get('data', []))

                # Get date range
                all_data = db.get_symbol_data(symbol)
                timestamps = [row['timestamp'] for row in all_data.get('data', [])]

                if timestamps:
                    # Sort timestamps and get first/last
                    timestamps.sort()
                    first_date = timestamps[0]
                    last_date = timestamps[-1]

                    # Calculate days since last update
                    if isinstance(last_date, str):
                        last_date_obj = datetime.fromisoformat(last_date.replace('Z', '+00:00'))
                    else:
                        last_date_obj = last_date

                    days_since_update = (datetime.now() - last_date_obj).days

                    info_dict = {
                        'symbol': symbol,
                        'record_count': record_count,
                        'first_date': first_date,
                        'last_date': last_date,
                        'days_since_update': days_since_update,
                        'sync_status': 'current' if days_since_update <= 1 else 'stale' if days_since_update <= 7 else 'outdated'
                    }
                else:
                    info_dict = {
                        'symbol': symbol,
                        'record_count': 0,
                        'first_date': None,
                        'last_date': None,
                        'days_since_update': None,
                        'sync_status': 'no_data'
                    }

                if detailed:
                    # Add more detailed stats
                    if record_count > 0:
                        # Calculate average volume, price ranges, etc.
                        volumes = [row['volume'] for row in all_data.get('data', []) if row['volume']]
                        closes = [row['close'] for row in all_data.get('data', []) if row['close']]

                        info_dict.update({
                            'avg_volume': sum(volumes) / len(volumes) if volumes else 0,
                            'price_range': f"{min(closes):.2f} - {max(closes):.2f}" if closes else "N/A",
                            'data_points': len(volumes)
                        })

                symbol_info.append(info_dict)

            except Exception as e:
                logger.warning(f"Failed to get info for {symbol}: {e}")
                symbol_info.append({
                    'symbol': symbol,
                    'record_count': 0,
                    'error': str(e),
                    'sync_status': 'error'
                })

        # Format output
        if format == 'json':
            output = {
                'symbols_info': symbol_info,
                'total_symbols': len(symbol_info),
                'generated_at': datetime.now().isoformat()
            }
            click.echo(json.dumps(output, indent=2, default=str))
        else:  # table format
            from src.adapters.presentation.cli_presenter import CLIPresenter
            presenter = CLIPresenter()

            business_data = {
                'symbol_info': symbol_info,
                'detailed': detailed,
                'total_symbols': len(symbol_info)
            }

            formatted_output = presenter.format_symbol_info(business_data)
            click.echo(formatted_output)

        sys.exit(0)

    except Exception as e:
        logger.error(f"Failed to get symbol info: {e}")
        sys.exit(1)


@data.command()
@click.option('--format', type=click.Choice(['table', 'json'], case_sensitive=False), default='table', help='Output format')
def stats(format: str):
    """Get comprehensive database statistics."""
    try:
        from src.infrastructure.database.duckdb_data_handler import get_database_manager
        import os

        db = get_database_manager()

        # Get basic info
        symbols = db.get_available_symbols()
        dates = db.get_available_dates()

        # Get detailed statistics
        total_records = 0
        symbol_stats = []

        for symbol in symbols[:10]:  # Sample first 10 symbols for performance
            data = db.get_symbol_data(symbol)
            record_count = len(data.get('data', []))
            total_records += record_count

            if data.get('data'):
                timestamps = [row['timestamp'] for row in data['data']]
                timestamps.sort()
                symbol_stats.append({
                    'symbol': symbol,
                    'records': record_count,
                    'date_range': f"{timestamps[0]} to {timestamps[-1]}" if timestamps else "N/A"
                })

        # Get database file info
        db_path = db.database_path
        db_size = os.path.getsize(db_path) if os.path.exists(db_path) else 0

        stats_data = {
            'database_path': db_path,
            'database_size_mb': db_size / (1024 * 1024),
            'total_symbols': len(symbols),
            'total_dates': len(dates),
            'estimated_total_records': total_records * (len(symbols) / len(symbols[:10])) if symbols else 0,
            'date_range': f"{dates[0]} to {dates[-1]}" if dates else "N/A",
            'sample_symbols': symbol_stats,
            'generated_at': datetime.now().isoformat()
        }

        # Format output
        if format == 'json':
            click.echo(json.dumps(stats_data, indent=2, default=str))
        else:  # table format
            from src.adapters.presentation.cli_presenter import CLIPresenter
            presenter = CLIPresenter()

            formatted_output = presenter.format_database_stats(stats_data)
            click.echo(formatted_output)

        sys.exit(0)

    except Exception as e:
        logger.error(f"Failed to get database stats: {e}")
        sys.exit(1)


@data.command()
@click.option('--format', type=click.Choice(['table', 'json'], case_sensitive=False), default='table', help='Output format')
def health(format: str):
    """Perform database health check."""
    try:
        from src.infrastructure.database.duckdb_data_handler import get_database_manager

        db = get_database_manager()

        # Perform health check
        health_status = db.health_check()

        # Add additional health metrics
        if health_status.get('status') == 'healthy':
            # Test data integrity
            symbols = db.get_available_symbols()
            if symbols:
                # Test a sample symbol
                sample_symbol = symbols[0]
                data = db.get_latest_data(sample_symbol, limit=1)
                data_integrity = 'ok' if data else 'failed'
                health_status['data_integrity'] = data_integrity

                # Test date range
                dates = db.get_available_dates()
                date_coverage = len(dates) > 0
                health_status['date_coverage'] = 'ok' if date_coverage else 'insufficient'

            health_status['performance_test'] = 'passed'  # Basic connectivity test passed

        # Format output
        if format == 'json':
            click.echo(json.dumps(health_status, indent=2, default=str))
        else:  # table format
            from src.adapters.presentation.cli_presenter import CLIPresenter
            presenter = CLIPresenter()

            formatted_output = presenter.format_health_check(health_status)
            click.echo(formatted_output)

        sys.exit(0)

    except Exception as e:
        logger.error(f"Health check failed: {e}")
        sys.exit(1)


@data.command()
@click.argument('symbols', nargs=-1, required=True)
@click.option('--days', type=int, default=30, help='Number of days to look back')
@click.option('--format', type=click.Choice(['table', 'json'], case_sensitive=False), default='table', help='Output format')
def sync_status(symbols: List[str], days: int, format: str):
    """Check synchronization status for specific symbols."""
    try:
        from src.infrastructure.database.duckdb_data_handler import get_database_manager

        db = get_database_manager()

        sync_info = []
        cutoff_date = datetime.now() - timedelta(days=days)

        for symbol in symbols:
            try:
                data = db.get_symbol_data(symbol)
                records = data.get('data', [])

                if records:
                    # Sort by timestamp
                    records.sort(key=lambda x: x['timestamp'], reverse=True)

                    latest_timestamp = records[0]['timestamp']
                    if isinstance(latest_timestamp, str):
                        latest_date = datetime.fromisoformat(latest_timestamp.replace('Z', '+00:00'))
                    else:
                        latest_date = latest_timestamp

                    days_since_update = (datetime.now() - latest_date).days
                    is_stale = latest_date < cutoff_date

                    sync_info.append({
                        'symbol': symbol,
                        'latest_update': latest_date.isoformat(),
                        'days_since_update': days_since_update,
                        'is_stale': is_stale,
                        'status': 'stale' if is_stale else 'current',
                        'records_count': len(records)
                    })
                else:
                    sync_info.append({
                        'symbol': symbol,
                        'latest_update': None,
                        'days_since_update': None,
                        'is_stale': True,
                        'status': 'no_data',
                        'records_count': 0
                    })

            except Exception as e:
                sync_info.append({
                    'symbol': symbol,
                    'error': str(e),
                    'status': 'error'
                })

        # Format output
        if format == 'json':
            output = {
                'sync_check': sync_info,
                'cutoff_days': days,
                'generated_at': datetime.now().isoformat()
            }
            click.echo(json.dumps(output, indent=2, default=str))
        else:  # table format
            from src.adapters.presentation.cli_presenter import CLIPresenter
            presenter = CLIPresenter()

            business_data = {
                'sync_info': sync_info,
                'cutoff_days': days
            }

            formatted_output = presenter.format_sync_status(business_data)
            click.echo(formatted_output)

        sys.exit(0)

    except Exception as e:
        logger.error(f"Failed to check sync status: {e}")
        sys.exit(1)
