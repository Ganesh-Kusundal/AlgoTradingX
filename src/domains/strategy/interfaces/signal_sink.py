#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Signal Sink Interface

Signal output contracts (to trading)
"""

from abc import ABC, abstractmethod
from src.domains.strategy.models.trading_signal import TradingSignal

class SignalSink(ABC):
    @abstractmethod
    def emit_signal(self, signal: TradingSignal) -> None:
        pass
        
    @abstractmethod
    def batch_emit_signals(self, signals: list) -> None:
        pass