from __future__ import annotations

from datetime import UTC, datetime
from threading import Event
from time import sleep

from PySide6.QtCore import QObject, Signal

from src.core.dto import Candle, Position, TradeDTO
from src.core.enums import TradingMode
from src.core.exchange_adapter import ExchangeAdapter
from src.core.models import PairConfig
from src.core.risk_manager import RiskManager
from src.core.strategy import TrendPullbackStrategy
from src.services.position_manager import PositionManager
from src.storage.repository import Repository


class TradingEngine(QObject):
    log_event = Signal(str)
    stats_updated = Signal(dict)
    pair_updated = Signal(int, str)

    def __init__(self, repository: Repository) -> None:
        super().__init__()
        self.repository = repository
        self.strategy = TrendPullbackStrategy()
        self.risk = RiskManager()
        self.exchange = ExchangeAdapter()
        self.positions = PositionManager()
        self._stop = Event()
        self.trading_mode = TradingMode.PAPER

    def set_mode(self, mode: TradingMode) -> None:
        self.trading_mode = mode

    def stop(self) -> None:
        self._stop.set()

    def run(self) -> None:
        self._stop.clear()
        while not self._stop.is_set():
            try:
                self._run_once()
            except Exception as exc:
                self.log_event.emit(f"Engine loop error: {exc}")
            interval = self.repository.get_setting_int("check_interval_sec") or 5
            sleep(interval)

    def _run_once(self) -> None:
        running = self.repository.get_pairs_by_status(["RUNNING", "IN_POSITION"])
        max_positions = self.repository.get_setting_int("max_concurrent_positions") or 3

        for pair in running:
            try:
                self._process_pair(pair.id, pair.exchange, pair.symbol, pair.in_position, max_positions)
            except Exception as exc:
                self.repository.mark_error(pair.id)
                self.log_event.emit(f"Pair {pair.symbol} failed: {exc}")

        stats = self.repository.get_trade_stats(self.trading_mode.value)
        self.stats_updated.emit(stats)

    def _process_pair(self, pair_id: int, exchange: str, symbol: str, in_position: bool, max_positions: int) -> None:
        cfg = PairConfig.from_dict(self.repository.get_pair_config_dict(pair_id))
        client = self.exchange.get_client(exchange, self.trading_mode == TradingMode.LIVE)
        ohlcv = self.exchange.fetch_ohlcv(client, symbol)
        candles = [Candle(*row) for row in ohlcv]
        mark_price = candles[-1].close

        if in_position:
            self._manage_open_position(pair_id, mark_price)
            return

        signal = self.strategy.evaluate(candles, cfg)
        if signal.side is None:
            self.log_event.emit(f"{symbol}: {signal.reason}")
            return

        decision = self.risk.can_open_position(
            open_positions=self.positions.count(),
            max_concurrent_positions=max_positions,
            mark_price=mark_price,
            config=cfg,
            api_health_ok=True,
        )
        if not decision.approved:
            self.log_event.emit(f"{symbol}: blocked by risk {decision.reason}")
            return

        if self.trading_mode == TradingMode.LIVE:
            self.exchange.set_margin_mode(client, symbol)
            self.exchange.set_leverage(client, symbol, cfg.leverage)
            self.exchange.create_market_order(client, symbol, signal.side, decision.quantity)

        tp_multiplier = 1 + cfg.tp_margin_pct / 100 if signal.side == "long" else 1 - cfg.tp_margin_pct / 100
        sl_multiplier = 1 - cfg.sl_margin_pct / 100 if signal.side == "long" else 1 + cfg.sl_margin_pct / 100
        position = Position(
            pair_id=pair_id,
            exchange=exchange,
            symbol=symbol,
            side=signal.side,
            entry_price=mark_price,
            quantity=decision.quantity,
            leverage=cfg.leverage,
            margin_usdt=cfg.margin_usdt,
            opened_at=datetime.now(UTC),
            tp_price=mark_price * tp_multiplier,
            sl_price=mark_price * sl_multiplier,
            break_even_enabled=cfg.break_even_enabled,
            break_even_trigger_pct=cfg.break_even_trigger_pct,
        )
        self.positions.add(position)
        self.repository.mark_in_position(pair_id)
        self.pair_updated.emit(pair_id, "IN_POSITION")
        self.log_event.emit(f"Opened {signal.side} {symbol}")

    def _manage_open_position(self, pair_id: int, mark_price: float) -> None:
        position = self.positions.get(pair_id)
        if not position:
            return

        if position.break_even_enabled and not position.stop_moved_to_breakeven:
            change_pct = abs((mark_price - position.entry_price) / position.entry_price) * 100
            if change_pct >= position.break_even_trigger_pct:
                position.sl_price = position.entry_price
                position.stop_moved_to_breakeven = True

        is_long = position.side == "long"
        tp_hit = mark_price >= position.tp_price if is_long else mark_price <= position.tp_price
        sl_hit = mark_price <= position.sl_price if is_long else mark_price >= position.sl_price
        if not (tp_hit or sl_hit):
            return

        pnl_pct = ((mark_price - position.entry_price) / position.entry_price) * 100
        if not is_long:
            pnl_pct *= -1
        pnl_pct *= position.leverage
        pnl_usdt = position.margin_usdt * pnl_pct / 100

        trade = TradeDTO(
            mode=self.trading_mode.value,
            exchange=position.exchange,
            symbol=position.symbol,
            side=position.side,
            entry_price=position.entry_price,
            exit_price=mark_price,
            quantity=position.quantity,
            leverage=position.leverage,
            pnl_usdt=pnl_usdt,
            return_pct=pnl_pct,
            opened_at=position.opened_at,
            closed_at=datetime.now(UTC),
            metadata={"close_reason": "tp" if tp_hit else "sl"},
        )
        self.repository.record_trade(trade)
        self.positions.remove(pair_id)
        self.repository.set_pair_status(pair_id, "RUNNING")
        self.pair_updated.emit(pair_id, "RUNNING")
        self.log_event.emit(f"Closed {position.symbol} pnl={pnl_usdt:.2f}")
