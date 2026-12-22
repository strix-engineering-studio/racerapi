"""Canonical response contracts shared by framework modules and applications."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict


class ErrorDetail(BaseModel):
    """Machine-readable and human-readable error information."""

    model_config = ConfigDict(extra="forbid")

    code: str
    message: str
    request_id: str
    details: list[dict[str, Any]] | None = None


class ErrorEnvelope(BaseModel):
    """Canonical error response body."""

    model_config = ConfigDict(extra="forbid")

    error: ErrorDetail


class SuccessEnvelope(BaseModel):
    """Canonical success response body."""

    model_config = ConfigDict(extra="forbid")

    status: str = "success"
    message: str = "ok"
    data: Any
