"""Lint-summary primitives for public contract pages."""

from __future__ import annotations

import reflex as rx

from contracting_hub.components.contract_catalog import status_badge
from contracting_hub.components.primitives import empty_state


def contract_lint_results_panel(
    *,
    has_lint_report: object,
    lint_status_label: object,
    lint_status_color_scheme: object,
    lint_summary_copy: object,
    error_count_label: object,
    warning_count_label: object,
    info_count_label: object,
    findings: object,
    has_findings: object,
    **props: object,
) -> rx.Component:
    """Render lint status, counts, and issue details for one public release."""
    typed_findings = rx.Var.create(findings).to(list[dict[str, str]])
    return rx.box(
        rx.cond(
            has_lint_report,
            rx.el.div(
                rx.el.div(
                    rx.el.h2("Lint results", class_name="hub-subtitle"),
                    status_badge(lint_status_label, lint_status_color_scheme),
                    class_name="hub-row",
                ),
                rx.el.p(lint_summary_copy, class_name="hub-muted"),
                rx.cond(
                    has_findings,
                    rx.fragment(
                        rx.el.div(
                            rx.el.span(error_count_label),
                            rx.el.span(warning_count_label),
                            rx.el.span(info_count_label),
                            class_name="hub-meta",
                        ),
                        rx.el.div(rx.foreach(typed_findings, _finding)),
                    ),
                ),
                class_name="hub-panel hub-stack",
                style={"--hub-gap": ".7rem"},
            ),
            empty_state(
                "Lint report unavailable",
                "This version has no stored lint results. Review its source before you reuse it.",
            ),
        ),
        **props,
    )


def _finding(finding: object) -> rx.Component:
    return rx.el.div(
        status_badge(finding["severity_label"], finding["severity_color_scheme"]),
        rx.el.span(finding["location_label"], class_name="hub-mono hub-muted"),
        rx.el.p(finding["message"], white_space="pre-wrap"),
        class_name="hub-finding",
    )


__all__ = ["contract_lint_results_panel"]
