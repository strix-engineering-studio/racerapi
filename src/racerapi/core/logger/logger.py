from __future__ import annotations

import contextvars
import json
import logging
from datetime import UTC, datetime
from typing import TypeAlias

from racerapi.core.config.settings import get_settings

RequestIdToken: TypeAlias = contextvars.Token[str | None]

_request_id_ctx: contextvars.ContextVar[str | None] = contextvars.ContextVar(
    "racerapi_request_id", default=None
)
_configured = False


class _RequestContextFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = _request_id_ctx.get() or "-"
        return True


class _StructuredFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.fromtimestamp(record.created, tz=UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "request_id": getattr(record, "request_id", "-"),
        }
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=True)


def set_request_id(request_id: str | None) -> RequestIdToken:
    """Set request-scoped logging context and return its reset token."""
    return _request_id_ctx.set(request_id)


def reset_request_id(token: RequestIdToken) -> None:
    """Restore the previous request-scoped logging context."""
    _request_id_ctx.reset(token)


def get_request_id() -> str | None:
    """Return the request ID bound to the current execution context."""
    return _request_id_ctx.get()


def configure_logging(level: str | int | None = None) -> None:
    global _configured
    if _configured:
        return

    settings = get_settings()
    if isinstance(level, int):
        resolved_level = level
    else:
        resolved_name = (level or settings.log_level).upper()
        resolved_level = getattr(logging, resolved_name, logging.INFO)

    root = logging.getLogger()
    root.setLevel(resolved_level)

    for handler in list(root.handlers):
        root.removeHandler(handler)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(_StructuredFormatter())
    stream_handler.addFilter(_RequestContextFilter())
    root.addHandler(stream_handler)
    root.addFilter(_RequestContextFilter())
    _configured = True


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
