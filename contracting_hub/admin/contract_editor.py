"""Admin contract editor page."""

from __future__ import annotations

import reflex as rx

from contracting_hub.admin.layout import (
    admin_page,
    admin_section,
    contract_facts,
    contract_workspace,
)
from contracting_hub.components.primitives import (
    bound_field,
    empty_state,
    link_button,
    message_banner,
    select,
    text_area,
)
from contracting_hub.models import ContractNetwork
from contracting_hub.states.admin_contract_editor import AdminContractEditorState
from contracting_hub.states.auth import AuthState
from contracting_hub.utils.meta import (
    ADMIN_CONTRACT_CREATE_ROUTE,
    ADMIN_CONTRACT_EDIT_ROUTE,
    ADMIN_CONTRACTS_ROUTE,
)

NEW_ROUTE = ADMIN_CONTRACT_CREATE_ROUTE
EDIT_ROUTE = ADMIN_CONTRACT_EDIT_ROUTE
ON_LOAD = [AuthState.guard_admin_route, AdminContractEditorState.load_page]
_state = AdminContractEditorState


def _identity_section() -> rx.Component:
    return admin_section(
        "What it is",
        rx.el.div(
            bound_field(
                _state,
                "Display name",
                "display_name",
                error=_state.display_name_error,
                placeholder="Escrow V2",
                required=True,
            ),
            bound_field(
                _state,
                "Short summary",
                "short_summary",
                error=_state.short_summary_error,
                placeholder="Streamlined settlement flow for escrow agreements.",
                required=True,
            ),
            bound_field(
                _state,
                "Page address",
                "slug",
                value="contract_slug_value",
                error=_state.slug_error,
                helper="The last part of the link. It cannot be changed later.",
                placeholder="escrow-v2",
                disabled=_state.is_edit_mode,
                required=True,
            ),
            bound_field(
                _state,
                "Xian contract name",
                "contract_name",
                error=_state.contract_name_error,
                helper="Follows the Xian naming rules, for example con_escrow_v2.",
                placeholder="con_escrow_v2",
                required=True,
            ),
            class_name="hub-form-grid",
        ),
        bound_field(
            _state,
            "Long description",
            "long_description",
            error=_state.long_description_error,
            control=text_area,
            placeholder="What it does, how it behaves, and what to know before using it.",
            rows="6",
        ),
    )


def _author_option(option) -> rx.Component:
    return rx.el.option(
        option["display_label"], " - ", option["secondary_label"], value=option["user_id"]
    )


def _author_section() -> rx.Component:
    return admin_section(
        "Author",
        rx.el.div(
            bound_field(
                _state,
                "Hub account",
                "author_user_id",
                rx.el.option("No hub account", value=""),
                rx.foreach(_state.author_options, _author_option),
                control=select,
                on_change=_state.select_author_user,
                helper="Links the contract to this person's public profile.",
            ),
            bound_field(
                _state,
                "Author name",
                "author_label",
                error=_state.author_assignment_error,
                helper="Only used when no hub account is selected.",
                placeholder="Core Team",
            ),
            class_name="hub-form-grid",
        ),
    )


def _secondary_category(option) -> rx.Component:
    return rx.el.button(
        rx.cond(option["is_secondary_selected"], rx.icon("check", size=15)),
        option["name"],
        type="button",
        title=option["description"],
        class_name="hub-button small",
        disabled=option["is_primary_selected"],
        on_click=_state.toggle_secondary_category(option["id"]),
        custom_attrs={"aria-pressed": option["is_secondary_selected"]},
    )


def _discovery_section() -> rx.Component:
    return admin_section(
        "Where people find it",
        rx.el.div(
            bound_field(
                _state,
                "Primary category",
                "primary_category_id",
                rx.el.option("Select a category", value=""),
                rx.foreach(
                    _state.category_options,
                    lambda option: rx.el.option(option["name"], value=option["id"]),
                ),
                control=select,
                on_change=_state.select_primary_category,
                error=_state.primary_category_error,
            ),
            bound_field(
                _state,
                "Tags",
                "tags",
                helper="Separate them with commas.",
                placeholder="escrow, treasury, settlement",
            ),
            bound_field(
                _state,
                "Placement",
                "featured",
                rx.el.option("Standard listing", value="no"),
                rx.el.option("Featured on the home page", value="yes"),
                control=select,
                value="featured_choice",
            ),
            bound_field(
                _state,
                "Network",
                "network",
                rx.el.option("Not tied to a network", value=""),
                *[
                    rx.el.option(member.value.title(), value=member.value)
                    for member in ContractNetwork
                ],
                control=select,
                error=_state.network_error,
            ),
            class_name="hub-form-grid",
        ),
        rx.el.div(
            rx.el.span("More categories", id="more-categories", class_name="hub-label"),
            rx.cond(
                _state.has_categories,
                rx.el.div(
                    rx.foreach(_state.category_options, _secondary_category),
                    class_name="hub-row",
                    style={"gap": ".5rem"},
                    custom_attrs={"role": "group", "aria-labelledby": "more-categories"},
                ),
                empty_state(
                    "No categories yet",
                    "Create one under Catalog operations before you save this contract.",
                ),
            ),
            message_banner(_state.secondary_categories_error, tone="error"),
            class_name="hub-field",
            custom_attrs={"data-testid": "admin-contract-editor-taxonomy"},
        ),
    )


def _links_section() -> rx.Component:
    return admin_section(
        "License and links",
        rx.el.div(
            *[
                bound_field(
                    _state,
                    label,
                    name,
                    error=getattr(_state, f"{name}_error"),
                    placeholder=placeholder,
                )
                for label, name, placeholder in (
                    ("License", "license_name", "MIT"),
                    (
                        "Documentation URL",
                        "documentation_url",
                        "https://docs.example.com/contracts/escrow-v2",
                    ),
                    (
                        "Source repository URL",
                        "source_repository_url",
                        "https://github.com/example/escrow-contracts",
                    ),
                )
            ],
            class_name="hub-form-grid",
        ),
    )


def _editor_form() -> rx.Component:
    return rx.form(
        _identity_section(),
        _author_section(),
        _discovery_section(),
        _links_section(),
        message_banner(_state.save_success_message, tone="success"),
        message_banner(_state.form_error_message, tone="error"),
        rx.el.div(
            rx.el.button(
                _state.editor_submit_label, type="submit", class_name="hub-button primary"
            ),
            link_button("Cancel", ADMIN_CONTRACTS_ROUTE),
            class_name="hub-row hub-save-bar",
        ),
        on_submit=_state.submit_form,
        class_name="hub-stack",
        style={"--hub-gap": "1.25rem"},
        custom_attrs={"data-testid": "admin-contract-editor-form"},
    )


def _editor_page() -> rx.Component:
    return admin_page(
        contract_workspace(
            rx.cond(_state.is_edit_mode, contract_facts(_state, _state.contract_name_value)),
            _editor_form(),
            state=_state,
            current="Details",
            hrefs={"Versions": _state.versions_href, "Relations": _state.relations_href},
        ),
        state=_state,
        test_id="admin-contract-editor",
        title=_state.editor_heading,
        intro=_state.editor_intro,
        subject="contract editor",
        loading="Reading the contract, categories and authors.",
    )


def new_contract() -> rx.Component:
    """Render the admin route for creating a contract."""
    return _editor_page()


def edit_contract() -> rx.Component:
    """Render the admin route for editing a contract."""
    return _editor_page()


__all__ = ["EDIT_ROUTE", "NEW_ROUTE", "ON_LOAD", "edit_contract", "new_contract"]
