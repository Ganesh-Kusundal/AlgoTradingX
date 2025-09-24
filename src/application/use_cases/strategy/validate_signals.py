#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Validate Signals Use Case
"""

class ValidateSignals:
    def __init__(self, signal_validator):
        self.signal_validator = signal_validator
        
    def execute(self, signals):
        """
        Validate and deduplicate signals
        """
        valid_signals = []
        for signal in signals:
            if self.signal_validator.validate_signal(signal):
                valid_signals.append(signal)
        return self.signal_validator.deduplicate_signals(valid_signals)