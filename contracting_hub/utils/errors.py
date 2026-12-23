"""Errors with a stable code that the UI and the API can report."""

from __future__ import annotations

from enum import StrEnum
from typing import Any


class CodedError[CodeT: StrEnum](Exception):
    """A failure identified by a stable code."""

    def __init__(
        self,
        code: CodeT,
        message: str,
        *,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.details = details or {}

    def as_payload(self) -> dict[str, Any]:
        """Serialize the failure for UI or API responses."""
        return {"code": self.code.value, "message": str(self), "details": self.details}


class FieldError[CodeT: StrEnum](CodedError[CodeT], ValueError):
    """A failure caused by the value of one input field."""

    def __init__(
        self,
        code: CodeT,
        message: str,
        *,
        field: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(code, message, details=details)
        self.field = field

    def as_payload(self) -> dict[str, Any]:
        return {**super().as_payload(), "field": self.field}
