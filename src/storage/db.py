from __future__ import annotations

from sqlalchemy import JSON, Boolean, Column, DateTime, Float, Integer, String, Text, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DB_URL = "sqlite:///trading_platform.db"

engine = create_engine(DB_URL, connect_args={"check_same_thread": False}, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False, future=True)
Base = declarative_base()


class PairRecord(Base):
    __tablename__ = "pairs"
    id = Column(Integer, primary_key=True)
    exchange = Column(String(24), nullable=False)
    symbol = Column(String(48), nullable=False)
    status = Column(String(24), nullable=False, default="STOPPED")
    config_json = Column(JSON, nullable=False, default=dict)
    autostart = Column(Boolean, nullable=False, default=False)
    in_position = Column(Boolean, nullable=False, default=False)
    error_message = Column(Text, nullable=True)


class SettingRecord(Base):
    __tablename__ = "settings"
    key = Column(String(128), primary_key=True)
    value = Column(String(512), nullable=False)


class ApiCredentialRecord(Base):
    __tablename__ = "api_credentials"
    exchange = Column(String(24), primary_key=True)
    api_key_enc = Column(Text, nullable=False)
    api_secret_enc = Column(Text, nullable=False)
    password_enc = Column(Text, nullable=True)
    last_test_ok = Column(Boolean, nullable=False, default=False)
    last_test_at = Column(DateTime, nullable=True)


class TradeRecord(Base):
    __tablename__ = "trades"
    id = Column(Integer, primary_key=True)
    mode = Column(String(16), nullable=False)
    exchange = Column(String(24), nullable=False)
    symbol = Column(String(48), nullable=False)
    side = Column(String(8), nullable=False)
    entry_price = Column(Float, nullable=False)
    exit_price = Column(Float, nullable=False)
    quantity = Column(Float, nullable=False)
    leverage = Column(Integer, nullable=False)
    pnl_usdt = Column(Float, nullable=False)
    return_pct = Column(Float, nullable=False)
    opened_at = Column(DateTime, nullable=False)
    closed_at = Column(DateTime, nullable=False)
    metadata_json = Column(JSON, nullable=False, default=dict)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
