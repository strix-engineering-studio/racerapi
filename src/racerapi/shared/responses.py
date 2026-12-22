"""Helpers for constructing stable API response envelopes."""

from __future__ import annotations

from typing import Any

from racerapi.shared.contracts import ErrorDetail, ErrorEnvelope, SuccessEnvelope


def success_response(data: Any, message: str = "ok") -> dict[str, Any]:
    """Return the canonical success envelope."""
    return SuccessEnvelope(data=data, message=message).model_dump()


def error_response(
    code: str,
    message: str,
    request_id: str,
    details: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Return the canonical error envelope."""
    return ErrorEnvelope(
        error=ErrorDetail(
            code=code,
            message=message,
            request_id=request_id,
            details=details,
        )
    ).model_dump(exclude_none=True)
