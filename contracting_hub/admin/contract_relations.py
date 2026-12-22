"""Admin contract-relation manager page."""

from __future__ import annotations

import reflex as rx

from contracting_hub.admin.layout import (
    admin_page,
    admin_section,
    contract_facts,
    contract_workspace,
    row_button,
)
from contracting_hub.components import contract_metadata_badge, status_badge
from contracting_hub.components.primitives import (
    bound_field,
    empty_state,
    message_banner,
    select,
    text_area,
)
from contracting_hub.models import ContractRelationType
from contracting_hub.services.admin_contract_relations import (
    format_admin_contract_relation_type_label,
)
from contracting_hub.states.admin_contract_relations import AdminContractRelationManagerState
from contracting_hub.states.auth import AuthState
from contracting_hub.utils.meta import ADMIN_CONTRACT_RELATIONS_ROUTE

ROUTE = ADMIN_CONTRACT_RELATIONS_ROUTE
ON_LOAD = [AuthState.guard_admin_route, AdminContractRelationManagerState.load_page]
_RELATION_TYPE_OPTIONS = tuple(
    (
        relation_type.value,
        format_admin_contract_relation_type_label(relation_type),
    )
    for relation_type in (
        ContractRelationType.DEPENDS_ON,
        ContractRelationType.COMPANION,
        ContractRelationType.EXAMPLE_FOR,
        ContractRelationType.EXTENDS,
        ContractRelationType.SUPERSEDES,
    )
)
_state = AdminContractRelationManagerState


def _target_option(option) -> rx.Component:
    return rx.el.option(
        option["display_name"],
        " (",
        option["contract_name"],
        ") - ",
        option["status_label"],
        value=option["contract_id"],
    )


def _relation_form() -> rx.Component:
    return admin_section(
        _state.relation_form_heading,
        message_banner(_state.save_success_message, tone="success"),
        message_banner(_state.form_error_message, tone="error"),
        rx.form(
            rx.el.div(
                bound_field(
                    _state,
                    "This contract",
                    "relation_type",
                    rx.el.option("Select relation type", value=""),
                    *[rx.el.option(label, value=value) for value, label in _RELATION_TYPE_OPTIONS],
                    control=select,
                    error=_state.relation_type_error,
                ),
                bound_field(
                    _state,
                    "Related contract",
                    "target_contract_id",
                    rx.el.option("Select related contract", value=""),
                    rx.foreach(_state.target_options, _target_option),
                    control=select,
                    error=_state.target_contract_error,
                ),
                class_name="hub-form-grid",
            ),
            bound_field(
                _state,
                "Internal note",
                "note",
                control=text_area,
                error=_state.note_error,
                helper="Optional. Only admins see it.",
                rows="3",
            ),
            rx.el.div(
                rx.el.button(
                    _state.relation_submit_label,
                    type="submit",
                    class_name="hub-button primary",
                    disabled=~_state.has_target_options,
                ),
                rx.cond(
                    _state.is_editing_relation,
                    rx.el.button(
                        "Cancel edit",
                        type="button",
                        class_name="hub-button",
                        on_click=_state.cancel_edit_relation,
                    ),
                ),
                class_name="hub-row",
            ),
            on_submit=_state.submit_form,
            class_name="hub-stack",
            style={"--hub-gap": "1.1rem"},
            custom_attrs={"data-testid": "admin-contract-relation-form"},
        ),
        test_id="admin-contract-relation-editor",
    )


def _relation_row(row, *, direction: str) -> rx.Component:
    outgoing = direction == "outgoing"
    edit = row_button("Edit", _state.start_edit_relation(row["relation_id"]))
    remove = row_button("Remove", _state.delete_relation(row["relation_id"]), danger=True)
    return rx.box(
        rx.el.div(
            rx.el.div(
                contract_metadata_badge(row["relation_label"]),
                rx.link(
                    row["counterpart_display_name"],
                    href=row["relation_manager_href"].to(str),
                    class_name="hub-text-link",
                ),
                rx.el.code(row["counterpart_contract_name"], class_name="hub-mono hub-muted"),
                status_badge(
                    row["counterpart_status_label"], row["counterpart_status_color_scheme"]
                ),
                class_name="hub-row",
                style={"gap": ".3rem .75rem"},
            ),
            rx.cond(row["note"], rx.el.p(row["note"], class_name="hub-muted")),
            class_name="hub-item-main",
        ),
        rx.el.div(*([edit, remove] if outgoing else []), class_name="hub-actions"),
        class_name="hub-admin-row",
        custom_attrs={"data-testid": f"admin-contract-relation-row-{direction}"},
    )


def _relations(
    direction: str, title: str, has_rows: object, rows: object, empty: str
) -> rx.Component:
    return admin_section(
        title,
        rx.cond(
            has_rows,
            rx.el.div(rx.foreach(rows, lambda row: _relation_row(row, direction=direction))),
            empty_state(f"No {direction} relations yet", empty),
        ),
        test_id=f"admin-contract-relation-{direction}",
    )


def index() -> rx.Component:
    """Render the admin contract-relation manager."""
    return admin_page(
        contract_workspace(
            contract_facts(_state, _state.contract_name),
            _relation_form(),
            _relations(
                "outgoing",
                "From this contract",
                _state.has_outgoing_relations,
                _state.outgoing_relations,
                "Add the first one with the form above.",
            ),
            _relations(
                "incoming",
                "From other contracts",
                _state.has_incoming_relations,
                _state.incoming_relations,
                "No other contract points to this one.",
            ),
            state=_state,
            current="Relations",
            hrefs={"Details": _state.metadata_edit_href, "Versions": _state.versions_href},
        ),
        state=_state,
        test_id="admin-contract-relation",
        title=_state.page_heading,
        intro=_state.page_intro,
        subject="relation manager",
        loading="Reading the links to and from this contract.",
    )


__all__ = ["ON_LOAD", "ROUTE", "index"]
