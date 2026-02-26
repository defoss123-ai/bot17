from __future__ import annotations

from src.storage.repository import Repository


class PerformanceTracker:
    def __init__(self, repository: Repository) -> None:
        self.repository = repository

    def summary(self, mode: str) -> dict:
        stats = self.repository.get_trade_stats(mode)
        stats["daily"] = self.repository.get_daily_stats(mode)
        return stats
