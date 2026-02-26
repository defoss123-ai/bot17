from __future__ import annotations

from typing import Any

from PySide6.QtCore import QThread
from PySide6.QtWidgets import QMainWindow, QTabWidget

from src.core.engine import TradingEngine
from src.core.enums import TradingMode
from src.core.exchange_adapter import ExchangeAdapter, ExchangeCredentials
from src.gui.tabs.api_tab import ApiTab
from src.gui.tabs.filters_tab import FiltersTab
from src.gui.tabs.logs_tab import LogsTab
from src.gui.tabs.pairs_tab import PairsTab
from src.gui.tabs.risk_tab import RiskTab
from src.gui.tabs.stats_tab import StatsTab
from src.gui.tabs.strategy_tab import StrategyTab
from src.services.performance_tracker import PerformanceTracker
from src.storage.repository import Repository


class EngineThread(QThread):
    def __init__(self, engine: TradingEngine) -> None:
        super().__init__()
        self.engine = engine

    def run(self) -> None:
        self.engine.run()


class MainWindow(QMainWindow):
    def __init__(self, repository: Repository) -> None:
        super().__init__()
        self.setWindowTitle("Multi-Exchange Futures Trading Platform")
        self.repository = repository
        self.engine = TradingEngine(repository)
        self.exchange_adapter = ExchangeAdapter()
        self.performance_tracker = PerformanceTracker(repository)
        self.engine_thread = EngineThread(self.engine)

        self.tabs = QTabWidget()
        self.pairs_tab = PairsTab(self)
        self.api_tab = ApiTab(self)
        self.strategy_tab = StrategyTab(self)
        self.filters_tab = FiltersTab(self)
        self.risk_tab = RiskTab(self)
        self.stats_tab = StatsTab()
        self.logs_tab = LogsTab()

        self.tabs.addTab(self.pairs_tab, "Pairs")
        self.tabs.addTab(self.api_tab, "API")
        self.tabs.addTab(self.strategy_tab, "Strategy")
        self.tabs.addTab(self.filters_tab, "Filters")
        self.tabs.addTab(self.risk_tab, "Risk")
        self.tabs.addTab(self.stats_tab, "Stats")
        self.tabs.addTab(self.logs_tab, "Logs")
        self.setCentralWidget(self.tabs)

        self.engine.log_event.connect(self.logs_tab.append)
        self.engine.stats_updated.connect(self._on_stats)
        self.engine.pair_updated.connect(self._on_pair_updated)

        self._autostart()
        self.engine_thread.start()
        self.pairs_tab.refresh()
        self._on_stats(self.performance_tracker.summary(TradingMode.PAPER.value))

    def closeEvent(self, event) -> None:  # noqa: N802
        self.engine.stop()
        self.engine_thread.quit()
        self.engine_thread.wait(2000)
        super().closeEvent(event)

    def _autostart(self) -> None:
        paper_on = self.repository.get_setting_bool("autostart_paper_enabled")
        live_on = self.repository.get_setting_bool("autostart_live_enabled")
        if self.engine.trading_mode == TradingMode.PAPER and not paper_on:
            return
        if self.engine.trading_mode == TradingMode.LIVE and not live_on:
            return
        for pair in self.repository.list_autostart_pairs():
            self.repository.set_pair_status(pair.id, "RUNNING")

    def _on_stats(self, base_stats: dict[str, Any]) -> None:
        mode = self.engine.trading_mode.value
        stats = dict(base_stats)
        stats["daily"] = self.repository.get_daily_stats(mode)
        self.stats_tab.update_stats(stats)

    def _on_pair_updated(self, *_args) -> None:
        self.pairs_tab.refresh()

    # Controller API used by tabs
    def list_pairs(self):
        return self.repository.list_pairs()

    def add_pair(self, exchange: str, symbol: str) -> None:
        pair = self.repository.add_pair(exchange, symbol)
        cfg = self.repository.get_global_defaults()
        cfg["leverage"] = int(cfg.get("default_leverage") or 3)
        self.repository.set_pair_config(pair.id, cfg, autostart=False)

    def delete_pair(self, pair_id: int) -> None:
        self.repository.delete_pair(pair_id)

    def set_pair_status(self, pair_id: int, status: str) -> None:
        self.repository.set_pair_status(pair_id, status)

    def start_all_pairs(self) -> None:
        for pair in self.repository.list_pairs():
            self.repository.set_pair_status(pair.id, "RUNNING")
        self.pairs_tab.refresh()

    def stop_all_pairs(self) -> None:
        self.repository.stop_all_pairs()
        self.pairs_tab.refresh()

    def force_close_pair_position(self, pair_id: int) -> None:
        self.engine.positions.remove(pair_id)
        self.repository.set_pair_status(pair_id, "RUNNING")

    def reset_pair_error(self, pair_id: int) -> None:
        self.repository.reset_pair_error(pair_id)

    def get_setting(self, key: str):
        return self.repository.get_setting(key)

    def set_setting(self, key: str, value: str) -> None:
        self.repository.set_setting(key, value)

    def save_api_credentials(self, exchange: str, api_key: str, api_secret: str, password: str | None) -> None:
        self.repository.save_api_credentials(exchange, api_key, api_secret, password)

    def test_api(self, exchange: str) -> bool:
        creds = self.repository.get_api_credentials(exchange)
        if creds is None:
            return False
        try:
            creds_obj = ExchangeCredentials(api_key=creds.api_key_enc, api_secret=creds.api_secret_enc, password=creds.password_enc)
            client = self.exchange_adapter.get_client(exchange, True, creds_obj)
            client.fetch_balance()
            self.repository.mark_api_test_success(exchange)
            return True
        except Exception as exc:
            self.logs_tab.append(f"API test failed for {exchange}: {exc}")
            return False
