from __future__ import annotations

from enum import Enum


class TradingMode(str, Enum):
    PAPER = "PAPER"
    LIVE = "LIVE"


class PairStatus(str, Enum):
    STOPPED = "STOPPED"
    RUNNING = "RUNNING"
    IN_POSITION = "IN_POSITION"
    ERROR = "ERROR"
