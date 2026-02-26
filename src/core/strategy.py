from __future__ import annotations

from src.core.dto import Candle, Signal
from src.core.indicators import atr, ema, rsi
from src.core.models import PairConfig


class TrendPullbackStrategy:
    def evaluate(self, candles: list[Candle], config: PairConfig) -> Signal:
        if len(candles) < max(config.ema_period + 2, config.rsi_period + 2, 20):
            return Signal(side=None, reason="insufficient_data")

        closes = [c.close for c in candles]
        highs = [c.high for c in candles]
        lows = [c.low for c in candles]
        volumes = [c.volume for c in candles]

        last = candles[-1]
        price = last.close
        ema_val = ema(closes[-config.ema_period :], config.ema_period)
        rsi_val = rsi(closes, config.rsi_period)
        atr_val = atr(highs, lows, closes)
        atr_pct = (atr_val / price) * 100 if price else 0.0
        spread_pct = ((last.high - last.low) / price) * 100 if price else 0.0

        if spread_pct > config.max_spread_pct:
            return Signal(None, "spread_filter")
        if not (config.min_atr_pct <= atr_pct <= config.max_atr_pct):
            return Signal(None, "atr_filter")
        if volumes[-1] < config.min_candle_volume:
            return Signal(None, "volume_filter")

        if price > ema_val and rsi_val < config.rsi_long_threshold:
            return Signal("long", "trend_pullback_long")
        if price < ema_val and rsi_val > config.rsi_short_threshold:
            return Signal("short", "trend_pullback_short")
        return Signal(None, "no_signal")
