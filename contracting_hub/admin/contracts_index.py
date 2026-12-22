"""Admin contract index page."""

from __future__ import annotations

import reflex as rx

from contracting_hub.admin.layout import admin_page, delete_button, row_button
from contracting_hub.components import contract_metadata_badge, status_badge
from contracting_hub.components.primitives import (
    SUBMIT_ON_CHANGE,
    empty_state,
    link_button,
    message_banner,
    select,
)
from contracting_hub.states.admin_contracts import AdminContractsState
from contracting_hub.states.auth import AuthState
from contracting_hub.utils.meta import ADMIN_CONTRACT_CREATE_ROUTE, ADMIN_CONTRACTS_ROUTE

ROUTE = ADMIN_CONTRACTS_ROUTE
ON_LOAD = [AuthState.guard_admin_route, AdminContractsState.load_page]


def _status_tab(tab) -> rx.Component:
    return rx.link(
        tab["label"],
        rx.el.span(tab["count"], class_name="hub-count"),
        href=tab["href"],
        custom_attrs={"aria-current": rx.cond(tab["is_active"], "page", "false")},
    )


def _filters() -> rx.Component:
    state = AdminContractsState
    return rx.box(
        rx.el.div(
            rx.el.nav(
                rx.foreach(state.status_tabs, _status_tab),
                class_name="hub-nav",
                custom_attrs={"aria-label": "Contract status"},
            ),
            link_button(
                "New contract",
                ADMIN_CONTRACT_CREATE_ROUTE,
                icon="plus",
                primary=True,
                custom_attrs={"data-testid": "admin-contract-create-trigger"},
            ),
            class_name="hub-toolbar",
        ),
        rx.form(
            rx.el.div(
                rx.icon("search", size=19),
                rx.el.input(
                    name="query",
                    type="search",
                    default_value=state.query,
                    placeholder="Search by name, author, tag or category",
                    custom_attrs={"aria-label": "Search contracts"},
                ),
                rx.el.button("Search", type="submit", class_name="hub-button primary"),
                class_name="hub-search",
            ),
            select(
                rx.el.option("Featured or not", value="all"),
                rx.el.option("Featured only", value="featured"),
                rx.el.option("Not featured", value="not_featured"),
                control_id="admin-featured",
                name="featured",
                default_value=state.selected_featured_filter,
                custom_attrs={**SUBMIT_ON_CHANGE, "aria-label": "Featured state"},
            ),
            on_submit=state.apply_filters,
            key=state.filter_form_key,
            class_name="hub-admin-search",
        ),
        class_name="hub-stack",
        style={"--hub-gap": "1rem"},
        custom_attrs={"data-testid": "admin-contract-filters"},
    )


def _contract_row(row) -> rx.Component:
    return rx.box(
        rx.el.div(
            rx.el.div(
                rx.link(
                    row["display_name"], href=row["edit_href"].to(str), class_name="hub-text-link"
                ),
                rx.el.code(row["contract_name"], class_name="hub-mono hub-muted"),
                status_badge(row["status_label"], row["status_color_scheme"]),
                rx.cond(row["featured_visible"], contract_metadata_badge(row["featured_label"])),
                class_name="hub-row",
                style={"gap": ".3rem .75rem"},
            ),
            rx.el.p(row["short_summary"]),
            rx.el.div(
                rx.el.span(row["author_name"]),
                rx.el.span(row["categories_label"]),
                rx.el.span(row["latest_version_label"]),
                rx.el.span("Updated ", row["updated_at_label"]),
                class_name="hub-meta",
            ),
            rx.cond(
                row["has_public_detail"],
                rx.fragment(),
                rx.el.p(row["action_hint"], class_name="hub-small hub-muted"),
            ),
            class_name="hub-item-main",
        ),
        rx.el.div(
            rx.link("Versions", href=row["versions_href"].to(str), class_name="hub-button small"),
            rx.cond(
                row["has_public_detail"],
                rx.link(
                    "Public page",
                    href=row["public_detail_href"].to(str),
                    class_name="hub-button small",
                ),
            ),
            rx.cond(
                row["can_publish"],
                row_button("Publish", AdminContractsState.publish_contract(row["slug"])),
            ),
            rx.cond(
                row["can_archive"],
                row_button("Archive", AdminContractsState.archive_contract(row["slug"])),
            ),
            rx.cond(
                row["can_delete"],
                delete_button(
                    row["display_name"], AdminContractsState.delete_contract(row["slug"])
                ),
            ),
            class_name="hub-actions",
        ),
        class_name="hub-admin-row",
        key=row["slug"],
        custom_attrs={"data-testid": "admin-contract-row"},
    )


def _results() -> rx.Component:
    state = AdminContractsState
    return rx.box(
        rx.el.p(state.result_count_label, class_name="hub-small hub-muted"),
        rx.cond(
            state.has_results,
            rx.el.div(rx.foreach(state.contract_rows, _contract_row), class_name="hub-list"),
            empty_state(
                "No contracts found",
                state.empty_state_body,
                link_button("Clear filters", state.clear_filters_href),
            ),
        ),
        class_name="hub-stack",
        style={"--hub-gap": ".75rem"},
        custom_attrs={"data-testid": "admin-contract-results"},
    )


def index() -> rx.Component:
    """Render the admin contract index."""
    return admin_page(
        _filters(),
        message_banner(AdminContractsState.action_success_message, tone="success"),
        message_banner(AdminContractsState.action_error_message, tone="error"),
        _results(),
        state=AdminContractsState,
        test_id="admin-contract",
        title="All contracts",
        intro="Publish, archive or edit any contract in the catalog.",
        subject="contracts",
        loading="Reading every contract and its status.",
    )


__all__ = ["ON_LOAD", "ROUTE", "index"]
