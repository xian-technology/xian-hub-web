"""Helpers for contract version source diffs."""

from __future__ import annotations

import difflib
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from contracting_hub.utils.errors import FieldError


class ContractVersionDiffServiceErrorCode(StrEnum):
    """Stable diff failures exposed to callers."""

    INVALID_CONTEXT_LINES = "invalid_context_lines"


class ContractVersionDiffServiceError(FieldError[ContractVersionDiffServiceErrorCode]):
    """Structured service error for version diff workflows."""


@dataclass(frozen=True)
class ContractVersionDiff:
    """Combined diff payload for a contract version comparison."""

    unified_diff: str | None
    summary: dict[str, Any]


def build_contract_diff_summary(
    *,
    previous_source_code: str | None,
    current_source_code: str,
    from_version: str | None = None,
    to_version: str | None = None,
    context_lines: int = 3,
) -> dict[str, Any]:
    """Return line-level summary metadata for a source comparison."""
    normalized_context_lines = _normalize_context_lines(context_lines)
    current_lines = current_source_code.splitlines()
    if previous_source_code is None:
        return {
            "from_version": from_version,
            "to_version": to_version,
            "has_previous_version": False,
            "has_changes": False,
            "added_lines": 0,
            "removed_lines": 0,
            "line_delta": len(current_lines),
            "from_line_count": 0,
            "to_line_count": len(current_lines),
            "hunk_count": 0,
            "context_lines": normalized_context_lines,
        }

    previous_lines = previous_source_code.splitlines()
    matcher = difflib.SequenceMatcher(a=previous_lines, b=current_lines)
    grouped_opcodes = tuple(matcher.get_grouped_opcodes(n=normalized_context_lines))
    added_lines = 0
    removed_lines = 0
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "insert":
            added_lines += j2 - j1
        elif tag == "delete":
            removed_lines += i2 - i1
        elif tag == "replace":
            removed_lines += i2 - i1
            added_lines += j2 - j1

    return {
        "from_version": from_version,
        "to_version": to_version,
        "has_previous_version": True,
        "has_changes": bool(added_lines or removed_lines),
        "added_lines": added_lines,
        "removed_lines": removed_lines,
        "line_delta": len(current_lines) - len(previous_lines),
        "from_line_count": len(previous_lines),
        "to_line_count": len(current_lines),
        "hunk_count": len(grouped_opcodes),
        "context_lines": normalized_context_lines,
    }


def build_unified_contract_diff(
    *,
    previous_source_code: str | None,
    current_source_code: str,
    from_version: str | None = None,
    to_version: str | None = None,
    context_lines: int = 3,
) -> str | None:
    """Render a unified diff for a version comparison."""
    normalized_context_lines = _normalize_context_lines(context_lines)
    if previous_source_code is None:
        return None

    diff_lines = difflib.unified_diff(
        previous_source_code.splitlines(keepends=True),
        current_source_code.splitlines(keepends=True),
        fromfile=_format_diff_label(from_version, fallback="previous"),
        tofile=_format_diff_label(to_version, fallback="current"),
        n=normalized_context_lines,
    )
    return "".join(diff_lines)


def build_contract_version_diff(
    *,
    previous_source_code: str | None,
    current_source_code: str,
    from_version: str | None = None,
    to_version: str | None = None,
    context_lines: int = 3,
) -> ContractVersionDiff:
    """Return both unified diff text and structured summary metadata."""
    return ContractVersionDiff(
        unified_diff=build_unified_contract_diff(
            previous_source_code=previous_source_code,
            current_source_code=current_source_code,
            from_version=from_version,
            to_version=to_version,
            context_lines=context_lines,
        ),
        summary=build_contract_diff_summary(
            previous_source_code=previous_source_code,
            current_source_code=current_source_code,
            from_version=from_version,
            to_version=to_version,
            context_lines=context_lines,
        ),
    )


def _format_diff_label(version: str | None, *, fallback: str) -> str:
    if version is None:
        return fallback
    return f"v{version}"


def _normalize_context_lines(context_lines: int) -> int:
    if isinstance(context_lines, int) and context_lines >= 0:
        return context_lines

    raise ContractVersionDiffServiceError(
        ContractVersionDiffServiceErrorCode.INVALID_CONTEXT_LINES,
        "Diff context_lines must be a non-negative integer.",
        field="context_lines",
        details={"context_lines": context_lines},
    )


__all__ = [
    "ContractVersionDiff",
    "ContractVersionDiffServiceError",
    "ContractVersionDiffServiceErrorCode",
    "build_contract_diff_summary",
    "build_contract_version_diff",
    "build_unified_contract_diff",
]
