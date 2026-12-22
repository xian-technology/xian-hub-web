"""Admin contract-version manager page."""

from __future__ import annotations

import reflex as rx

from contracting_hub.admin.layout import (
    admin_page,
    admin_section,
    contract_facts,
    contract_workspace,
)
from contracting_hub.components import (
    contract_lint_results_panel,
    contract_metadata_badge,
    contract_version_diff_viewer,
    status_badge,
)
from contracting_hub.components.primitives import (
    bound_field,
    empty_state,
    message_banner,
    text_area,
)
from contracting_hub.states.admin_contract_versions import AdminContractVersionManagerState
from contracting_hub.states.auth import AuthState
from contracting_hub.utils.meta import ADMIN_CONTRACT_VERSIONS_ROUTE

ROUTE = ADMIN_CONTRACT_VERSIONS_ROUTE
ON_LOAD = [AuthState.guard_admin_route, AdminContractVersionManagerState.load_page]
_state = AdminContractVersionManagerState


def _version_editor() -> rx.Component:
    return admin_section(
        "New version",
        bound_field(
            _state,
            "Version",
            "semantic_version",
            error=_state.semantic_version_error,
            helper="A number that was never used before, for example 1.2.0.",
            placeholder="1.2.0",
        ),
        bound_field(
            _state,
            "Source code",
            "source_code",
            error=_state.source_code_error,
            control=text_area,
            helper="Compared with the latest saved version when you preview.",
            placeholder="@export\ndef contract_entrypoint():\n    return 'ready'\n",
            rows="20",
            spell_check=False,
            style={"fontFamily": "var(--hub-font-mono)", "fontSize": ".9rem"},
        ),
        bound_field(
            _state,
            "What changed",
            "changelog",
            error=_state.changelog_error,
            control=text_area,
            helper="Optional. Readers see this in the version history.",
            rows="4",
        ),
        message_banner(_state.save_success_message, tone="success"),
        message_banner(_state.form_error_message, tone="error"),
        rx.el.div(
            rx.el.button(
                "Preview lint and diff",
                type="button",
                class_name="hub-button",
                on_click=_state.run_preview,
            ),
            rx.el.button(
                "Save draft version",
                type="button",
                class_name="hub-button",
                on_click=_state.save_draft_version,
            ),
            rx.el.button(
                "Publish version",
                type="button",
                class_name="hub-button primary",
                disabled=_state.preview_ready & ~_state.preview_can_publish,
                on_click=_state.publish_version,
            ),
            class_name="hub-row",
        ),
        rx.el.p(_state.preview_publish_hint, class_name="hub-small hub-muted"),
        note="A saved version is never overwritten. Every save adds a new one.",
        test_id="admin-contract-version-editor",
    )


def _preview() -> rx.Component:
    return rx.cond(
        _state.preview_ready,
        rx.fragment(
            contract_lint_results_panel(
                has_lint_report=_state.preview_ready,
                lint_status_label=_state.preview_lint_status_label,
                lint_status_color_scheme=_state.preview_lint_status_color_scheme,
                lint_summary_copy=_state.preview_lint_summary_copy,
                error_count_label=_state.preview_lint_error_count_label,
                warning_count_label=_state.preview_lint_warning_count_label,
                info_count_label=_state.preview_lint_info_count_label,
                findings=_state.preview_lint_findings,
                has_findings=_state.has_preview_lint_findings,
                custom_attrs={"data-testid": "admin-contract-version-lint-preview"},
            ),
            contract_version_diff_viewer(
                selected_version=_state.preview_target_version_label,
                previous_version=_state.preview_diff_previous_version,
                has_previous_version=_state.preview_diff_has_previous_version,
                has_diff_content=_state.has_preview_diff_content,
                added_lines_label=_state.preview_diff_added_lines_label,
                removed_lines_label=_state.preview_diff_removed_lines_label,
                unified_diff=_state.preview_diff_unified_text,
                custom_attrs={"data-testid": "admin-contract-version-diff-preview"},
            ),
        ),
    )


def _version_row(row) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.cond(
                row["has_public_detail"],
                rx.link(
                    row["semantic_version"],
                    href=row["public_detail_href"].to(str),
                    class_name="hub-text-link hub-mono",
                ),
                rx.el.b(row["semantic_version"], class_name="hub-mono"),
            ),
            status_badge(row["status_label"], row["status_color_scheme"]),
            status_badge(row["lint_status_label"], row["lint_status_color_scheme"]),
            rx.cond(row["is_latest_published"], contract_metadata_badge("Latest public")),
            class_name="hub-row",
            style={"gap": ".4rem .6rem"},
        ),
        rx.el.div(
            rx.el.span("Saved ", row["created_at_label"]),
            rx.el.span("Published ", row["published_at_label"]),
            rx.el.span("Compared with: ", row["previous_version_label"]),
            class_name="hub-meta",
        ),
        class_name="hub-item-main hub-admin-entry",
    )


def _history() -> rx.Component:
    return admin_section(
        _state.version_count_label,
        rx.cond(
            _state.has_version_history,
            rx.el.div(rx.foreach(_state.version_rows, _version_row)),
            empty_state(
                "No versions yet",
                "Paste the source, preview it, then save the first version.",
            ),
        ),
        test_id="admin-contract-version-history",
    )


def index() -> rx.Component:
    """Render the admin route for managing contract versions."""
    return admin_page(
        contract_workspace(
            contract_facts(_state, _state.contract_name),
            rx.el.div(
                rx.el.div(
                    _version_editor(),
                    _preview(),
                    class_name="hub-stack",
                    style={"--hub-gap": "1.25rem"},
                ),
                _history(),
                class_name="hub-split",
            ),
            state=_state,
            current="Versions",
            hrefs={"Details": _state.metadata_edit_href, "Relations": _state.relations_href},
        ),
        state=_state,
        test_id="admin-contract-version",
        title=_state.page_heading,
        intro=_state.page_intro,
        subject="version manager",
        loading="Reading the saved versions.",
    )


__all__ = ["ON_LOAD", "ROUTE", "index"]
