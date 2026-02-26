# Multi-Exchange Futures Trading Platform

Professional modular futures trading platform with a PySide6 GUI, trading engine, strategy/risk layers, ccxt exchange integration, and SQLite persistence.

## Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m src.app
```

## Implemented Features

- Strict layered architecture (`gui -> engine/services -> repository -> db`).
- Multi-exchange futures adapters for Binance, Bybit, OKX, and MEXC via `ccxt`.
- PAPER and LIVE mode execution flow.
- Trend-pullback strategy using EMA, RSI, ATR, spread, and volume filters.
- Risk manager with max concurrent positions, leverage checks, and position sizing.
- Pair-level configuration with autostart and leverage controls.
- Engine loop in background thread with Qt signal-based UI updates.
- Trade recording and statistics (total PnL, win rate, avg return, daily stats).
- API credential storage and health test state tracking.
- Comprehensive GUI tabs: Pairs, API, Strategy, Filters, Risk, Stats, Logs.

## Architecture Decisions

- **Repository-only DB access**: The trading engine never talks directly to SQLAlchemy.
- **Thread safety**: Open positions are managed with a lock-protected `PositionManager`; GUI updates only use Qt signals.
- **Session per DB method**: Every repository method opens/closes its own session; no global mutable session.
- **Explicit contracts**: Repository exposes only the mandated public API surface.
- **Resilience**: Engine catches pair-level and loop-level exceptions and marks pair state to avoid crashes.

## Notes

- `LIVE` mode assumes valid exchange credentials and exchange-side permissions.
- Credentials are currently persisted as plaintext placeholders (`*_enc` columns) and should be encrypted in production.
