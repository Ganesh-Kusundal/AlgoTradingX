#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.scanners.volume_spike_scanner import VolumeSpikeScanner
from src.scanners.support_resistance_scanner import SupportResistanceScanner

if __name__ == "__main__":
    print("Debugging scanner instantiation...")
    try:
        volume_scanner = VolumeSpikeScanner()
        print("VolumeSpikeScanner instantiated successfully")
        sr_scanner = SupportResistanceScanner()
        print("SupportResistanceScanner instantiated successfully")
    except Exception as e:
        print(f"Error: {e}")
