from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from racerapi.core.config import settings

_engine: Engine | None = None
_SessionLocal = None

if TYPE_CHECKING:
    engine: Engine


def init_engine(database_url: str | None = None) -> Engine:
    """Create and return a SQLAlchemy engine and session factory."""
    global _engine, _SessionLocal
    url = database_url or settings.database_url
    connect_args = {}
    engine_kwargs = {}
    if url.startswith("sqlite"):
        if ":memory:" in url:
            engine_kwargs["poolclass"] = StaticPool
        connect_args["check_same_thread"] = False

    _engine = create_engine(
        url, future=True, connect_args=connect_args, **engine_kwargs
    )
    _SessionLocal = sessionmaker(
        bind=_engine, autoflush=False, autocommit=False, class_=Session
    )
    return _engine


def get_engine(database_url: str | None = None) -> Engine:
    if _engine is None:
        return init_engine(database_url)
    return _engine


def get_session_maker():
    if _SessionLocal is None:
        init_engine()
    return _SessionLocal


def get_session() -> Session:
    return get_session_maker()()


def set_engine(engine: Engine) -> None:
    """Override the engine (useful for tests)."""
    global _engine, _SessionLocal
    _engine = engine
    _SessionLocal = sessionmaker(
        bind=_engine, autoflush=False, autocommit=False, class_=Session
    )


def __getattr__(name: str):
    if name == "engine":
        return get_engine()
    raise AttributeError(name)


__all__ = ["get_engine", "get_session", "get_session_maker", "set_engine", "engine"]
