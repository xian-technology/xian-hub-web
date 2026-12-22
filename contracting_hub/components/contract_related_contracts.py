"""Related-contract navigation for public contract pages."""

from __future__ import annotations

import reflex as rx

from contracting_hub.components.contract_catalog import contract_metadata_badge
from contracting_hub.components.primitives import empty_state


def contract_related_contracts(
    *,
    outgoing_relations: object,
    incoming_relations: object,
    has_outgoing_relations: object,
    has_incoming_relations: object,
    **props: object,
) -> rx.Component:
    """Render contracts this one points to, then those that point back."""
    return rx.box(
        rx.cond(
            has_outgoing_relations,
            _relation_group("This contract links to", outgoing_relations),
        ),
        rx.cond(
            has_incoming_relations,
            _relation_group("Linked from", incoming_relations),
        ),
        rx.cond(
            ~(rx.Var.create(has_outgoing_relations) | rx.Var.create(has_incoming_relations)).bool(),
            empty_state(
                "No related contracts",
                "Nothing in the public catalog is linked to this contract yet.",
            ),
        ),
        class_name="hub-stack",
        **props,
    )


def _relation_group(title: str, relations: object) -> rx.Component:
    return rx.el.section(
        rx.el.h2(title, class_name="hub-subtitle", style={"marginBottom": ".7rem"}),
        rx.el.div(rx.foreach(relations, _related_contract), class_name="hub-list"),
    )


def _related_contract(relation: object) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.link(
                    relation["display_name"],
                    href=relation["href"].to(str),
                    class_name="hub-item-link",
                ),
                rx.el.code(relation["contract_name"], class_name="hub-mono hub-muted"),
                class_name="hub-row",
            ),
            rx.el.p(relation["short_summary"], class_name="hub-muted"),
            class_name="hub-item-main",
        ),
        rx.el.div(
            contract_metadata_badge(relation["relation_label"]),
            rx.el.span(relation["latest_version_label"], class_name="hub-mono hub-muted"),
            class_name="hub-item-side",
        ),
        class_name="hub-item",
    )


__all__ = ["contract_related_contracts"]
