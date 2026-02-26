from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import case, func, select

from src.core.dto import TradeDTO
from src.storage.db import ApiCredentialRecord, PairRecord, SessionLocal, SettingRecord, TradeRecord


class Repository:
    def list_pairs(self) -> list[PairRecord]:
        with SessionLocal() as session:
            return list(session.scalars(select(PairRecord).order_by(PairRecord.id)).all())

    def get_pair(self, pair_id: int) -> PairRecord | None:
        with SessionLocal() as session:
            return session.get(PairRecord, pair_id)

    def add_pair(self, exchange: str, symbol: str) -> PairRecord:
        with SessionLocal() as session:
            rec = PairRecord(exchange=exchange.lower(), symbol=symbol.upper(), status="STOPPED", config_json={})
            session.add(rec)
            session.commit()
            return rec

    def delete_pair(self, pair_id: int) -> None:
        with SessionLocal() as session:
            rec = session.get(PairRecord, pair_id)
            if rec:
                session.delete(rec)
                session.commit()

    def set_pair_status(self, pair_id: int, status: str) -> None:
        with SessionLocal() as session:
            rec = session.get(PairRecord, pair_id)
            if rec:
                rec.status = status
                session.commit()

    def stop_all_pairs(self) -> None:
        with SessionLocal() as session:
            for rec in session.scalars(select(PairRecord)).all():
                rec.status = "STOPPED"
            session.commit()

    def get_pairs_by_status(self, status_list: list[str]) -> list[PairRecord]:
        with SessionLocal() as session:
            q = select(PairRecord).where(PairRecord.status.in_(status_list))
            return list(session.scalars(q).all())

    def list_autostart_pairs(self) -> list[PairRecord]:
        with SessionLocal() as session:
            q = select(PairRecord).where(PairRecord.autostart.is_(True))
            return list(session.scalars(q).all())

    def set_pair_config(self, pair_id: int, config_json: dict[str, Any], autostart: bool) -> None:
        with SessionLocal() as session:
            rec = session.get(PairRecord, pair_id)
            if rec:
                rec.config_json = config_json
                rec.autostart = autostart
                session.commit()

    def get_pair_config_dict(self, pair_id: int) -> dict[str, Any]:
        with SessionLocal() as session:
            rec = session.get(PairRecord, pair_id)
            return dict(rec.config_json or {}) if rec else {}

    def get_global_defaults(self) -> dict[str, Any]:
        keys = [
            "ema_period", "rsi_period", "rsi_long_threshold", "rsi_short_threshold", "tp_margin_pct", "sl_margin_pct",
            "break_even_enabled", "break_even_trigger_pct", "max_spread_pct", "min_atr_pct", "max_atr_pct",
            "min_candle_volume", "margin_usdt", "default_leverage"
        ]
        data: dict[str, Any] = {}
        for key in keys:
            data[key] = self.get_setting(key)
        return data

    def mark_in_position(self, pair_id: int) -> None:
        with SessionLocal() as session:
            rec = session.get(PairRecord, pair_id)
            if rec:
                rec.in_position = True
                rec.status = "IN_POSITION"
                rec.error_message = None
                session.commit()

    def mark_error(self, pair_id: int) -> None:
        with SessionLocal() as session:
            rec = session.get(PairRecord, pair_id)
            if rec:
                rec.status = "ERROR"
                rec.in_position = False
                rec.error_message = "runtime error"
                session.commit()

    def reset_pair_error(self, pair_id: int) -> None:
        with SessionLocal() as session:
            rec = session.get(PairRecord, pair_id)
            if rec:
                rec.error_message = None
                if rec.status == "ERROR":
                    rec.status = "STOPPED"
                session.commit()

    def get_setting(self, key: str) -> str | None:
        with SessionLocal() as session:
            rec = session.get(SettingRecord, key)
            return rec.value if rec else None

    def set_setting(self, key: str, value: str) -> None:
        with SessionLocal() as session:
            rec = session.get(SettingRecord, key)
            if rec:
                rec.value = str(value)
            else:
                session.add(SettingRecord(key=key, value=str(value)))
            session.commit()

    def get_setting_int(self, key: str) -> int:
        return int(self.get_setting(key) or 0)

    def get_setting_float(self, key: str) -> float:
        return float(self.get_setting(key) or 0.0)

    def get_setting_bool(self, key: str) -> bool:
        return str(self.get_setting(key) or "false").lower() in {"1", "true", "yes", "on"}

    def ensure_default_settings(self) -> None:
        defaults = {
            "check_interval_sec": "5",
            "max_concurrent_positions": "3",
            "autostart_paper_enabled": "true",
            "autostart_live_enabled": "false",
            "margin_usdt": "50",
            "default_leverage": "3",
            "ema_period": "20",
            "rsi_period": "14",
            "rsi_long_threshold": "35",
            "rsi_short_threshold": "65",
            "tp_margin_pct": "1.2",
            "sl_margin_pct": "0.7",
            "break_even_enabled": "true",
            "break_even_trigger_pct": "0.6",
            "max_spread_pct": "0.25",
            "min_atr_pct": "0.1",
            "max_atr_pct": "2.5",
            "min_candle_volume": "1000",
        }
        with SessionLocal() as session:
            for k, v in defaults.items():
                rec = session.get(SettingRecord, k)
                if rec is None:
                    session.add(SettingRecord(key=k, value=v))
            session.commit()

    def save_api_credentials(self, exchange: str, api_key_enc: str, api_secret_enc: str, password_enc: str | None) -> None:
        with SessionLocal() as session:
            rec = session.get(ApiCredentialRecord, exchange.lower())
            if rec:
                rec.api_key_enc = api_key_enc
                rec.api_secret_enc = api_secret_enc
                rec.password_enc = password_enc
            else:
                session.add(ApiCredentialRecord(exchange=exchange.lower(), api_key_enc=api_key_enc, api_secret_enc=api_secret_enc, password_enc=password_enc))
            session.commit()

    def get_api_credentials(self, exchange: str) -> ApiCredentialRecord | None:
        with SessionLocal() as session:
            return session.get(ApiCredentialRecord, exchange.lower())

    def has_api_credentials(self, exchange: str) -> bool:
        return self.get_api_credentials(exchange) is not None

    def mark_api_test_success(self, exchange: str) -> None:
        with SessionLocal() as session:
            rec = session.get(ApiCredentialRecord, exchange.lower())
            if rec:
                rec.last_test_ok = True
                rec.last_test_at = datetime.now(UTC)
                session.commit()

    def api_test_recent_ok(self, exchange: str) -> bool:
        rec = self.get_api_credentials(exchange)
        if not rec or not rec.last_test_ok or rec.last_test_at is None:
            return False
        return rec.last_test_at >= datetime.now(UTC) - timedelta(hours=24)

    def get_trade_stats(self, mode: str) -> dict[str, float]:
        with SessionLocal() as session:
            q = select(
                func.count(TradeRecord.id),
                func.coalesce(func.sum(TradeRecord.pnl_usdt), 0.0),
                func.coalesce(func.avg(TradeRecord.return_pct), 0.0),
                func.coalesce(func.sum(case((TradeRecord.pnl_usdt > 0, 1), else_=0)), 0),
            ).where(TradeRecord.mode == mode)
            total, pnl, avg_return, wins = session.execute(q).one()
            win_rate = (wins / total * 100) if total else 0.0
            return {"trades": float(total), "total_pnl": float(pnl), "avg_return": float(avg_return), "win_rate": float(win_rate)}

    def get_daily_stats(self, mode: str) -> list[dict[str, Any]]:
        with SessionLocal() as session:
            day = func.date(TradeRecord.closed_at)
            q = (
                select(day.label("day"), func.count(TradeRecord.id), func.sum(TradeRecord.pnl_usdt))
                .where(TradeRecord.mode == mode)
                .group_by(day)
                .order_by(day.desc())
            )
            return [{"day": r[0], "trades": int(r[1]), "pnl": float(r[2] or 0.0)} for r in session.execute(q).all()]

    def record_trade(self, trade_dto: TradeDTO) -> None:
        with SessionLocal() as session:
            session.add(
                TradeRecord(
                    mode=trade_dto.mode,
                    exchange=trade_dto.exchange,
                    symbol=trade_dto.symbol,
                    side=trade_dto.side,
                    entry_price=trade_dto.entry_price,
                    exit_price=trade_dto.exit_price,
                    quantity=trade_dto.quantity,
                    leverage=trade_dto.leverage,
                    pnl_usdt=trade_dto.pnl_usdt,
                    return_pct=trade_dto.return_pct,
                    opened_at=trade_dto.opened_at,
                    closed_at=trade_dto.closed_at,
                    metadata_json=trade_dto.metadata,
                )
            )
            session.commit()
