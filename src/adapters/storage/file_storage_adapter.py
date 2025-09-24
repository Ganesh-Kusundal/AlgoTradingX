#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File storage adapter for saving results and data.
"""

import json
import logging
from typing import Dict, Any
from pathlib import Path
from datetime import datetime

# Port imports
from src.application.ports.storage_port import StoragePort

logger = logging.getLogger(__name__)


class FileStorageAdapter(StoragePort):
    """File storage adapter for saving results to files."""
    
    def __init__(self, storage_dir: str = "data/results"):
        """
        Initialize file storage adapter.
        
        Args:
            storage_dir: Directory to store files
        """
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
    def save_backtest_results(self, results: Dict[str, Any]) -> bool:
        """
        Save backtest results to file.
        
        Args:
            results: Backtest results to save
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create results directory with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            results_dir = self.storage_dir / f"backtest_{timestamp}"
            results_dir.mkdir(parents=True, exist_ok=True)
            
            # Save results
            results_file = results_dir / "results.json"
            with open(results_file, 'w') as f:
                json.dump(results, f, indent=2, default=str)
                
            logger.info(f"Backtest results saved to {results_file}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving backtest results: {e}")
            return False
            
    def load_backtest_results(self, run_id: str) -> Dict[str, Any]:
        """
        Load backtest results from file.
        
        Args:
            run_id: ID of backtest run to load
            
        Returns:
            Backtest results
        """
        try:
            results_file = self.storage_dir / f"backtest_{run_id}" / "results.json"
            if results_file.exists():
                with open(results_file, 'r') as f:
                    return json.load(f)
                    
            logger.warning(f"Backtest results not found for run {run_id}")
            return {}
            
        except Exception as e:
            logger.error(f"Error loading backtest results: {e}")
            return {}
            
    def save_trade_data(self, trades: list) -> bool:
        """
        Save trade data to file.
        
        Args:
            trades: List of trades to save
            
        Returns:
            True if successful, False otherwise
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            trades_file = self.storage_dir / f"trades_{timestamp}.json"
            
            # Convert trades to serializable format
            serializable_trades = []
            for trade in trades:
                serializable_trades.append({
                    'trade_id': getattr(trade, 'trade_id', ''),
                    'order_id': getattr(trade, 'order_id', ''),
                    'symbol': str(getattr(trade, 'symbol', '')),
                    'quantity': float(getattr(trade, 'quantity', 0)),
                    'price': float(getattr(trade, 'price', 0)),
                    'commission': float(getattr(trade, 'commission', 0)),
                    'timestamp': getattr(trade, 'timestamp', '').isoformat() if hasattr(trade, 'timestamp') else ''
                })
            
            with open(trades_file, 'w') as f:
                json.dump(serializable_trades, f, indent=2)
                
            logger.info(f"Trade data saved to {trades_file}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving trade data: {e}")
            return False
            
    def close(self):
        """Clean up resources."""
        logger.info("File storage adapter closed")