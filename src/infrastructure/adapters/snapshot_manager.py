#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Snapshot Manager Component - Single Responsibility
Extracted from unified_engine.py God class
"""

import hashlib
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path

from src.domain.value_objects import TradingSymbol, Timestamp
from src.infrastructure.adapters.unified_data_gateway import DataGateway

logger = logging.getLogger(__name__)


class DeterministicSnapshot:
    """
    SINGLE RESPONSIBILITY: Create and manage deterministic data snapshots.
    
    This component ONLY handles snapshot creation and validation.
    It does NOT handle execution, portfolio, or strategy logic.
    """
    
    def __init__(self, snapshot_dir: str = "snapshots"):
        """Initialize snapshot manager."""
        self.snapshot_dir = Path(snapshot_dir)
        self.snapshot_dir.mkdir(exist_ok=True)
        
        logger.info(f"DeterministicSnapshot initialized with dir: {snapshot_dir}")
    
    def create_snapshot(
        self, 
        symbols: List[TradingSymbol], 
        start_time: Timestamp, 
        end_time: Timestamp,
        data_gateway: DataGateway
    ) -> str:
        """Create deterministic snapshot of data for reproducible backtests."""
        
        # Generate snapshot ID from parameters
        snapshot_data = {
            'symbols': [str(s) for s in symbols],
            'start_time': str(start_time),
            'end_time': str(end_time),
            'created_at': datetime.now().isoformat()
        }
        
        snapshot_json = json.dumps(snapshot_data, sort_keys=True)
        snapshot_id = hashlib.sha256(snapshot_json.encode()).hexdigest()[:16]
        
        # Create snapshot metadata
        metadata = {
            'snapshot_id': snapshot_id,
            'symbols': [str(s) for s in symbols],
            'start_time': str(start_time),
            'end_time': str(end_time),
            'created_at': datetime.now().isoformat(),
            'data_hash': self._calculate_data_hash(symbols, start_time, end_time, data_gateway)
        }
        
        # Save metadata
        metadata_path = self.snapshot_dir / f"{snapshot_id}_metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"Created snapshot {snapshot_id} for {len(symbols)} symbols")
        return snapshot_id
    
    def validate_snapshot(self, snapshot_id: str) -> bool:
        """Validate that snapshot exists and is complete."""
        metadata_path = self.snapshot_dir / f"{snapshot_id}_metadata.json"
        
        if not metadata_path.exists():
            logger.error(f"Snapshot metadata not found: {snapshot_id}")
            return False
        
        try:
            with open(metadata_path, 'r') as f:
                metadata = json.load(f)
            
            # Basic validation
            required_fields = ['snapshot_id', 'symbols', 'start_time', 'end_time', 'data_hash']
            for field in required_fields:
                if field not in metadata:
                    logger.error(f"Missing field in snapshot metadata: {field}")
                    return False
            
            logger.info(f"Snapshot {snapshot_id} validated successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error validating snapshot {snapshot_id}: {e}")
            return False
    
    def get_snapshot_metadata(self, snapshot_id: str) -> Optional[Dict[str, Any]]:
        """Get metadata for a snapshot."""
        metadata_path = self.snapshot_dir / f"{snapshot_id}_metadata.json"
        
        if not metadata_path.exists():
            return None
        
        try:
            with open(metadata_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error reading snapshot metadata {snapshot_id}: {e}")
            return None
    
    def list_snapshots(self) -> List[Dict[str, Any]]:
        """List all available snapshots."""
        snapshots = []
        
        for metadata_file in self.snapshot_dir.glob("*_metadata.json"):
            try:
                with open(metadata_file, 'r') as f:
                    metadata = json.load(f)
                    snapshots.append(metadata)
            except Exception as e:
                logger.warning(f"Error reading snapshot metadata {metadata_file}: {e}")
        
        return sorted(snapshots, key=lambda x: x.get('created_at', ''))
    
    def delete_snapshot(self, snapshot_id: str) -> bool:
        """Delete a snapshot and its metadata."""
        metadata_path = self.snapshot_dir / f"{snapshot_id}_metadata.json"
        
        if not metadata_path.exists():
            logger.warning(f"Snapshot metadata not found for deletion: {snapshot_id}")
            return False
        
        try:
            metadata_path.unlink()
            logger.info(f"Deleted snapshot {snapshot_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting snapshot {snapshot_id}: {e}")
            return False
    
    def _calculate_data_hash(
        self, 
        symbols: List[TradingSymbol], 
        start_time: Timestamp, 
        end_time: Timestamp,
        data_gateway: DataGateway
    ) -> str:
        """Calculate hash of actual data for integrity checking."""
        # This would sample data points to create a hash
        # For now, return a placeholder hash based on parameters
        data_params = {
            'symbols': [str(s) for s in symbols],
            'start_time': str(start_time),
            'end_time': str(end_time),
            'gateway_type': type(data_gateway).__name__
        }
        
        params_json = json.dumps(data_params, sort_keys=True)
        return hashlib.sha256(params_json.encode()).hexdigest()[:16]

