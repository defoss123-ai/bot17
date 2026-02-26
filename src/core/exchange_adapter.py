from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import ccxt


SUPPORTED_EXCHANGES = {
    "binance": ccxt.binance,
    "bybit": ccxt.bybit,
    "okx": ccxt.okx,
    "mexc": ccxt.mexc,
}


@dataclass(slots=True)
class ExchangeCredentials:
    api_key: str
    api_secret: str
    password: str | None = None


class ExchangeAdapter:
    def __init__(self) -> None:
        self._clients: dict[tuple[str, bool], Any] = {}

    def get_client(self, exchange: str, live: bool, credentials: ExchangeCredentials | None = None) -> Any:
        key = (exchange.lower(), live)
        if key in self._clients:
            return self._clients[key]
        if exchange.lower() not in SUPPORTED_EXCHANGES:
            raise ValueError(f"Unsupported exchange: {exchange}")

        opts: dict[str, Any] = {
            "enableRateLimit": True,
            "options": {"defaultType": "future"},
        }
        if live and credentials:
            opts.update({"apiKey": credentials.api_key, "secret": credentials.api_secret})
            if credentials.password:
                opts["password"] = credentials.password
        client = SUPPORTED_EXCHANGES[exchange.lower()](opts)
        self._clients[key] = client
        return client

    def fetch_ohlcv(self, client: Any, symbol: str, timeframe: str = "5m", limit: int = 100) -> list[list[float]]:
        return client.fetch_ohlcv(symbol=symbol, timeframe=timeframe, limit=limit)

    def fetch_ticker(self, client: Any, symbol: str) -> dict:
        return client.fetch_ticker(symbol)

    def set_leverage(self, client: Any, symbol: str, leverage: int) -> None:
        if hasattr(client, "set_leverage"):
            client.set_leverage(leverage, symbol)

    def set_margin_mode(self, client: Any, symbol: str, mode: str = "isolated") -> None:
        if hasattr(client, "set_margin_mode"):
            client.set_margin_mode(mode, symbol)

    def create_market_order(self, client: Any, symbol: str, side: str, amount: float) -> dict:
        normalized = "buy" if side.lower() == "long" else "sell"
        return client.create_order(symbol=symbol, type="market", side=normalized, amount=amount)

    def fetch_positions(self, client: Any, symbols: list[str]) -> list[dict]:
        if hasattr(client, "fetch_positions"):
            return client.fetch_positions(symbols)
        return []
