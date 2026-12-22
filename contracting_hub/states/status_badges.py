"""The words and tones every page uses for publication and lint status."""

from __future__ import annotations

from contracting_hub.models import LintStatus, PublicationStatus

_PUBLICATION_TONES = {
    PublicationStatus.PUBLISHED: "grass",
    PublicationStatus.DEPRECATED: "orange",
    PublicationStatus.ARCHIVED: "orange",
}
_LINT_BADGES = {
    LintStatus.PASS: ("Pass", "grass"),
    LintStatus.WARN: ("Warn", "orange"),
    LintStatus.FAIL: ("Fail", "tomato"),
}
_NO_LINT_BADGE = ("Unavailable", "gray")
_ERROR_BADGE = ("Error", "tomato")
_WARNING_BADGE = ("Warning", "orange")
_SEVERITY_BADGES = {
    "error": _ERROR_BADGE,
    "fatal": _ERROR_BADGE,
    "warn": _WARNING_BADGE,
    "warning": _WARNING_BADGE,
}
_INFO_BADGE = ("Info", "gray")


def publication_status_label(status: PublicationStatus | None) -> str:
    return "Pending" if status is None else status.value.replace("_", " ").title()


def publication_status_color_scheme(status: PublicationStatus | None) -> str:
    return _PUBLICATION_TONES.get(status, "gray")


def lint_status_label(status: LintStatus | None) -> str:
    return _LINT_BADGES.get(status, _NO_LINT_BADGE)[0]


def lint_status_color_scheme(status: LintStatus | None) -> str:
    return _LINT_BADGES.get(status, _NO_LINT_BADGE)[1]


def lint_severity_label(severity: str) -> str:
    return _SEVERITY_BADGES.get(severity.strip().lower(), _INFO_BADGE)[0]


def lint_finding_color_scheme(severity: str) -> str:
    return _SEVERITY_BADGES.get(severity.strip().lower(), _INFO_BADGE)[1]


def lint_finding_location(line: int | None, column: int | None) -> str:
    """Name the finding's place; the linter reports 0 for a position it does not know."""
    if line is None or line <= 0:
        return "General finding"
    return f"Line {line}" if column is None or column <= 0 else f"Line {line}, Column {column}"
