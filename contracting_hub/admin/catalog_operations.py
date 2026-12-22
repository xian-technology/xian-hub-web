"""Admin catalog-operations page."""

from __future__ import annotations

import reflex as rx

from contracting_hub.admin.layout import admin_page, admin_section, delete_button, row_button
from contracting_hub.components import code_panel, contract_metadata_badge, status_badge
from contracting_hub.components.primitives import (
    bound_field,
    empty_state,
    message_banner,
    text_area,
)
from contracting_hub.states.admin_catalog_operations import AdminCatalogOperationsState
from contracting_hub.states.auth import AuthState
from contracting_hub.utils.meta import ADMIN_OPERATIONS_ROUTE

ROUTE = ADMIN_OPERATIONS_ROUTE
ON_LOAD = [AuthState.guard_admin_route, AdminCatalogOperationsState.load_page]
_state = AdminCatalogOperationsState


def _category_field(label: str, name: str, **props: object) -> rx.Component:
    return bound_field(
        _state,
        label,
        name,
        form="category",
        value=f"category_{name}_value",
        error=getattr(_state, f"category_{name}_error"),
        **props,
    )


def _category_form() -> rx.Component:
    return rx.form(
        rx.el.h3(_state.category_form_heading, class_name="hub-subtitle"),
        _category_field("Name", "name", placeholder="DeFi"),
        _category_field(
            "Page address",
            "slug",
            placeholder="defi",
            helper="Lowercase letters, numbers, hyphens or underscores.",
        ),
        _category_field("Description", "description", control=text_area, rows="3"),
        _category_field(
            "Sort order",
            "sort_order",
            input_mode="numeric",
            placeholder="0",
            helper="Lower numbers come first.",
        ),
        rx.el.div(
            rx.el.button(
                _state.category_submit_label, type="submit", class_name="hub-button primary"
            ),
            rx.cond(
                _state.is_editing_category,
                rx.el.button(
                    "Cancel",
                    type="button",
                    class_name="hub-button",
                    on_click=_state.cancel_category_edit,
                ),
            ),
            class_name="hub-row",
        ),
        on_submit=_state.submit_category_form,
        class_name="hub-stack",
        style={"--hub-gap": "1rem"},
        custom_attrs={"data-testid": "admin-category-form"},
    )


def _category_row(row) -> rx.Component:
    return rx.box(
        rx.el.div(
            rx.el.div(
                rx.el.b(row["name"]),
                rx.el.code(row["slug"], class_name="hub-mono hub-muted"),
                class_name="hub-row",
                style={"gap": ".3rem .75rem"},
            ),
            rx.cond(row["description"], rx.el.p(row["description"], class_name="hub-muted")),
            rx.el.div(
                rx.el.span(row["contract_count_label"]),
                rx.el.span("Sort order ", row["sort_order_label"]),
                class_name="hub-meta",
            ),
            class_name="hub-item-main",
        ),
        rx.el.div(
            row_button("Edit", _state.start_edit_category(row["category_id"])),
            rx.cond(
                row["can_delete"],
                delete_button(row["name"], _state.delete_category(row["category_id"])),
            ),
            class_name="hub-actions",
        ),
        class_name="hub-admin-row",
        custom_attrs={"data-testid": "admin-category-row"},
    )


def _categories() -> rx.Component:
    return admin_section(
        "Categories",
        message_banner(_state.category_success_message, tone="success"),
        message_banner(_state.category_form_error, tone="error"),
        rx.el.div(
            rx.cond(
                _state.has_categories,
                rx.el.div(rx.foreach(_state.category_rows, _category_row)),
                empty_state(
                    "No categories yet", "Create the first one so people can filter contracts."
                ),
            ),
            _category_form(),
            class_name="hub-split",
        ),
        note="People filter the contract list by these. One in use cannot be deleted.",
        test_id="admin-category-manager",
    )


def _featured_row(row) -> rx.Component:
    toggle = _state.toggle_contract_featured(row["slug"])
    return rx.box(
        rx.el.div(
            rx.el.div(
                rx.link(
                    row["display_name"], href=row["edit_href"].to(str), class_name="hub-text-link"
                ),
                rx.el.code(row["contract_name"], class_name="hub-mono hub-muted"),
                status_badge(row["status_label"], row["status_color_scheme"]),
                rx.cond(row["is_featured"], contract_metadata_badge("Featured")),
                class_name="hub-row",
                style={"gap": ".3rem .75rem"},
            ),
            rx.el.div(
                rx.el.span(row["author_name"]),
                rx.el.span(row["categories_label"]),
                rx.el.span(row["latest_public_version"]),
                class_name="hub-meta",
            ),
            class_name="hub-item-main",
        ),
        rx.el.div(
            rx.cond(
                row["is_featured"],
                row_button("Remove spotlight", toggle),
                row_button("Feature contract", toggle),
            ),
            class_name="hub-actions",
        ),
        class_name="hub-admin-row",
        custom_attrs={"data-testid": "admin-featured-contract-row"},
    )


def _featured() -> rx.Component:
    return admin_section(
        "Featured contracts",
        message_banner(_state.featured_success_message, tone="success"),
        message_banner(_state.featured_error_message, tone="error"),
        rx.cond(
            _state.has_featured_contracts,
            rx.el.div(rx.foreach(_state.featured_contract_rows, _featured_row)),
            empty_state(
                "No public contracts yet", "Publish a contract version first, then feature it here."
            ),
        ),
        note="Featured contracts get their own list on the home page.",
        test_id="admin-featured-curation",
    )


def _audit_row(row) -> rx.Component:
    return rx.box(
        rx.el.div(
            rx.el.b(row["summary"]),
            contract_metadata_badge(row["action_label"]),
            class_name="hub-row",
            style={"gap": ".3rem .75rem"},
        ),
        rx.el.div(
            rx.el.span(row["admin_label"]),
            rx.el.span(row["created_at_label"]),
            class_name="hub-meta",
        ),
        rx.cond(
            row["has_details"],
            rx.el.details(
                rx.el.summary("Show the recorded values"),
                code_panel(
                    row["details_pretty_json"], language="json", summary=(row["entity_type_label"],)
                ),
            ),
        ),
        class_name="hub-item-main hub-admin-entry",
        custom_attrs={"data-testid": "admin-audit-log-row"},
    )


def _audit_log() -> rx.Component:
    return admin_section(
        "Audit log",
        rx.cond(
            _state.has_audit_logs,
            rx.el.div(rx.foreach(_state.audit_log_rows, _audit_row)),
            empty_state("No records yet", "Every admin change is recorded here."),
        ),
        note="The latest admin changes, newest first. Records cannot be edited.",
        test_id="admin-audit-log",
    )


def index() -> rx.Component:
    """Render the admin catalog-operations workspace."""
    return admin_page(
        _categories(),
        _featured(),
        _audit_log(),
        state=_state,
        test_id="admin-catalog",
        title="Catalog operations",
        intro="Categories, featured contracts and the record of every admin change.",
        subject="catalog operations",
        loading="Reading categories, featured contracts and the audit log.",
        route=ROUTE,
    )


__all__ = ["ON_LOAD", "ROUTE", "index"]
