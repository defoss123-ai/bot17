from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class Candle:
    timestamp: int
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass(slots=True)
class Signal:
    side: str | None
    reason: str


@dataclass(slots=True)
class Position:
    pair_id: int
    exchange: str
    symbol: str
    side: str
    entry_price: float
    quantity: float
    leverage: int
    margin_usdt: float
    opened_at: datetime
    tp_price: float
    sl_price: float
    break_even_enabled: bool
    break_even_trigger_pct: float
    stop_moved_to_breakeven: bool = False


@dataclass(slots=True)
class TradeDTO:
    mode: str
    exchange: str
    symbol: str
    side: str
    entry_price: float
    exit_price: float
    quantity: float
    leverage: int
    pnl_usdt: float
    return_pct: float
    opened_at: datetime
    closed_at: datetime
    metadata: dict[str, Any]
