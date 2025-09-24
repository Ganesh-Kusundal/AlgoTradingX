#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scanner CLI Commands

CLI commands for market scanner operations.
"""

import click
from typing import List, Optional
from datetime import datetime, date
from decimal import Decimal

from src.application.services.scanning.scanner_application_service import ScannerApplicationService
from src.domain.interfaces.scanning.scan_criteria import ScanCriteria
from src.domain.interfaces.scanning.scanner_registry_port import ScannerRegistryPort
from src.domain.value_objects.market_data.symbol import Symbol

class ScannerCommandsCLI:
    def __init__(self, scanner_app_service: ScannerApplicationService, 
                 registry_port: ScannerRegistryPort):
        self.scanner_app_service = scanner_app_service
        self.registry_port = registry_port
        
    def list_scanners(self):
        """
        List all available scanners.
        """
        try:
            # Get scanner status
            status = self.scanner_app_service.get_scanner_status()
            
            click.echo("Available Scanners:")
            click.echo("=" * 50)
            
            for scanner_type, metadata in status.get('scanner_metadata', {}).items():
                health_info = status.get('health_status', {}).get(scanner_type, {})
                health_status = health_info.get('status', 'UNKNOWN')
                
                click.echo(f"  {scanner_type}")
                click.echo(f"    Status: {health_status}")
                click.echo(f"    Description: {metadata.get('description', 'No description')}")
                click.echo(f"    Category: {metadata.get('category', 'general')}")
                click.echo()
                
        except Exception as e:
            click.echo(f"Error listing scanners: {e}")
            return False
            
    def run_single_scan(self, scanner_type: str, symbols: List[str], 
                       scan_date: str = None, volume_threshold: float = None,
                       price_min: float = None, price_max: float = None,
                       max_results: int = 50):
        """
        Run a single scanner on specified symbols.
        """
        try:
            # Validate scanner exists
            if not self.scanner_app_service.is_scanner_registered(scanner_type):
                click.echo(f"Scanner '{scanner_type}' not found")
                available = self.scanner_app_service.get_available_scanners()
                if available:
                    click.echo(f"Available scanners: {', '.join(available)}")
                return False
                
            # Parse scan date
            if scan_date:
                try:
                    scan_date_obj = datetime.strptime(scan_date, "%Y-%m-%d").date()
                except ValueError:
                    click.echo("Invalid date format. Use YYYY-MM-DD")
                    return False
            else:
                scan_date_obj = date.today()
                
            # Create scan criteria
            symbol_objects = [Symbol(value=symbol) for symbol in symbols]
            
            criteria_dict = {
                'symbols': symbol_objects,
                'scan_date': scan_date_obj,
                'max_results': max_results
            }
            
            # Add volume criteria if specified
            if volume_threshold:
                criteria_dict['volume_spike_threshold'] = Decimal(str(volume_threshold))
                
            # Add price criteria if specified
            if price_min:
                criteria_dict['min_price'] = Decimal(str(price_min))
            if price_max:
                criteria_dict['max_price'] = Decimal(str(price_max))
                
            criteria = ScanCriteria(**criteria_dict)
            
            # Validate configuration
            validation_result = self.scanner_app_service.validate_scan_configuration(
                scanner_type, criteria)
                
            if not validation_result['is_valid']:
                click.echo("Invalid scan configuration:")
                for issue in validation_result['issues']:
                    click.echo(f"  - {issue}")
                return False
                
            # Execute scan
            click.echo(f"Running {scanner_type} scan on {len(symbols)} symbols...")
            results = self.scanner_app_service.execute_single_scan(scanner_type, criteria)
            
            # Display results
            click.echo(f"\nScan completed: {len(results)} results found")
            click.echo("=" * 60)
            
            for i, result in enumerate(results[:20], 1):  # Show top 20
                click.echo(f"{i:2d}. {result.symbol.value}")
                click.echo(f"    Strength: {result.signal_strength:.2f}")
                click.echo(f"    Confidence: {result.confidence:.2f}")
                click.echo(f"    Risk Score: {result.risk_score:.2f}")
                click.echo(f"    Quality Score: {result.get_quality_score():.2f}")
                
                if result.current_price:
                    click.echo(f"    Current Price: {result.current_price.value:.2f}")
                    
                if result.scanner_data:
                    # Display scanner-specific data
                    for key, value in list(result.scanner_data.items())[:3]:  # Show first 3 items
                        click.echo(f"    {key}: {value}")
                        
                click.echo()
                
            if len(results) > 20:
                click.echo(f"... and {len(results) - 20} more results")
                
            return True
            
        except Exception as e:
            click.echo(f"Error running scan: {e}")
            return False
            
    def run_multi_scanner_scan(self, scanner_types: List[str], symbols: List[str],
                              scan_date: str = None, max_results: int = 50):
        """
        Run multiple scanners on specified symbols.
        """
        try:
            # Parse scan date
            if scan_date:
                try:
                    scan_date_obj = datetime.strptime(scan_date, "%Y-%m-%d").date()
                except ValueError:
                    click.echo("Invalid date format. Use YYYY-MM-DD")
                    return False
            else:
                scan_date_obj = date.today()
                
            # Create scan criteria
            symbol_objects = [Symbol(value=symbol) for symbol in symbols]
            criteria = ScanCriteria(
                symbols=symbol_objects,
                scan_date=scan_date_obj,
                max_results=max_results
            )
            
            # Execute multi-scanner scan
            click.echo(f"Running multi-scanner scan with {len(scanner_types)} scanners...")
            results = self.scanner_app_service.execute_multi_scanner_scan(scanner_types, criteria)
            
            # Display results
            click.echo("\nMulti-scanner scan completed:")
            click.echo("=" * 60)
            
            for scanner_type, scanner_results in results.items():
                click.echo(f"\n{scanner_type.upper()} ({len(scanner_results)} results):")
                click.echo("-" * 40)
                
                for i, result in enumerate(scanner_results[:10], 1):  # Show top 10 per scanner
                    click.echo(f"  {i:2d}. {result.symbol.value}")
                    click.echo(f"      Strength: {result.signal_strength:.2f}")
                    click.echo(f"      Quality: {result.get_quality_score():.2f}")
                    
                if len(scanner_results) > 10:
                    click.echo(f"      ... and {len(scanner_results) - 10} more")
                    
            # Get consolidated results
            consolidated = self.scanner_app_service.get_consolidated_results(results, max_results=30)
            click.echo(f"\nCONSOLIDATED TOP OPPORTUNITIES ({len(consolidated)} unique):")
            click.echo("=" * 60)
            
            for i, result in enumerate(consolidated, 1):
                click.echo(f"{i:2d}. {result.symbol.value}")
                click.echo(f"    Quality Score: {result.get_quality_score():.2f}")
                click.echo(f"    Scanner: {result.scanner_type}")
                click.echo(f"    Strength: {result.signal_strength:.2f}")
                click.echo(f"    Confidence: {result.confidence:.2f}")
                if result.current_price:
                    click.echo(f"    Price: {result.current_price.value:.2f}")
                click.echo()
                
            return True
            
        except Exception as e:
            click.echo(f"Error running multi-scanner scan: {e}")
            return False
            
    def get_market_overview(self, symbols: List[str] = None):
        """
        Get comprehensive market overview.
        """
        try:
            click.echo("Generating market overview...")
            
            # For now, we'll create a simple overview
            # In a real implementation, this would call the scanner app's market overview method
            
            # Get available scanners
            scanner_status = self.scanner_app_service.get_scanner_status()
            available_scanners = scanner_status.get('available_scanners', [])
            
            click.echo("\nMARKET OVERVIEW:")
            click.echo("=" * 50)
            click.echo(f"Active Scanners: {len(available_scanners)}")
            click.echo(f"Scanner Types: {', '.join(available_scanners)}")
            
            if symbols:
                click.echo(f"Symbols Analyzed: {len(symbols)}")
                click.echo(f"Symbols: {', '.join(symbols[:10])}{'...' if len(symbols) > 10 else ''}")
            else:
                click.echo("Analyzing all available symbols")
                
            # This would be enhanced in a real implementation
            click.echo("\nNote: Full market overview requires implementation of market data integration")
            
            return True
            
        except Exception as e:
            click.echo(f"Error generating market overview: {e}")
            return False