from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class PairConfig:
    ema_period: int = 20
    rsi_period: int = 14
    rsi_long_threshold: float = 35.0
    rsi_short_threshold: float = 65.0
    tp_margin_pct: float = 1.2
    sl_margin_pct: float = 0.7
    break_even_enabled: bool = True
    break_even_trigger_pct: float = 0.6
    max_spread_pct: float = 0.25
    min_atr_pct: float = 0.1
    max_atr_pct: float = 2.5
    min_candle_volume: float = 1000.0
    margin_usdt: float = 50.0
    leverage: int = 3

    @classmethod
    def from_dict(cls, raw: dict) -> "PairConfig":
        valid = {k: raw.get(k, getattr(cls(), k)) for k in cls.__dataclass_fields__.keys()}
        return cls(**valid)

    def to_dict(self) -> dict:
        return {k: getattr(self, k) for k in self.__dataclass_fields__.keys()}
