from __future__ import annotations

from threading import Lock

from src.core.dto import Position


class PositionManager:
    def __init__(self) -> None:
        self._lock = Lock()
        self._positions: dict[int, Position] = {}

    def list_positions(self) -> list[Position]:
        with self._lock:
            return list(self._positions.values())

    def get(self, pair_id: int) -> Position | None:
        with self._lock:
            return self._positions.get(pair_id)

    def add(self, position: Position) -> None:
        with self._lock:
            self._positions[position.pair_id] = position

    def remove(self, pair_id: int) -> Position | None:
        with self._lock:
            return self._positions.pop(pair_id, None)

    def count(self) -> int:
        with self._lock:
            return len(self._positions)
