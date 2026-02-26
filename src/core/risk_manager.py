from __future__ import annotations

from dataclasses import dataclass

from src.core.models import PairConfig


@dataclass(slots=True)
class RiskDecision:
    approved: bool
    reason: str
    quantity: float = 0.0


class RiskManager:
    def can_open_position(
        self,
        *,
        open_positions: int,
        max_concurrent_positions: int,
        mark_price: float,
        config: PairConfig,
        api_health_ok: bool,
    ) -> RiskDecision:
        if open_positions >= max_concurrent_positions:
            return RiskDecision(False, "max_concurrent_positions")
        if not api_health_ok:
            return RiskDecision(False, "api_health")
        if config.leverage <= 0:
            return RiskDecision(False, "invalid_leverage")
        if mark_price <= 0:
            return RiskDecision(False, "invalid_price")

        notional = config.margin_usdt * config.leverage
        quantity = notional / mark_price
        if quantity <= 0:
            return RiskDecision(False, "invalid_size")
        return RiskDecision(True, "ok", quantity=quantity)
