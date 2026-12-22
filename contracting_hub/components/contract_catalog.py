"""Reusable contract-catalog presentation primitives."""

from __future__ import annotations

from typing import Literal

import reflex as rx

BadgeTone = Literal["neutral", "success", "warning", "danger"]
_BADGE_SCHEMES: dict[BadgeTone, str | None] = {
    "neutral": None,
    "success": "grass",
    "warning": "orange",
    "danger": "tomato",
}


def contract_metadata_badge(label: object, *, tone: BadgeTone = "neutral") -> rx.Component:
    """Render one short status or category."""
    scheme = _BADGE_SCHEMES[tone]
    return rx.badge(label, variant="soft", **({"color_scheme": scheme} if scheme else {}))


def status_badge(label: object, color_scheme: object) -> rx.Component:
    """Render a badge whose tone is only known in the browser."""
    return rx.match(
        color_scheme,
        ("grass", contract_metadata_badge(label, tone="success")),
        ("orange", contract_metadata_badge(label, tone="warning")),
        ("tomato", contract_metadata_badge(label, tone="danger")),
        contract_metadata_badge(label),
    )


def contract_card(
    *,
    display_name: object,
    contract_name: object,
    short_summary: object,
    href: object,
    version: object,
    star_count: object,
    rating_headline: object,
    rating_detail: object,
    rating_empty: object,
    context_label: object,
    author_name: object | None = None,
    badges: tuple[rx.Component, ...] = (),
    **props: object,
) -> rx.Component:
    """Render one contract as a list row. The whole row opens the contract."""
    return rx.box(
        rx.el.div(
            rx.el.div(
                rx.link(display_name, href=href, class_name="hub-item-link"),
                rx.el.code(contract_name, class_name="hub-mono hub-muted"),
                *badges,
                class_name="hub-row",
                style={"gap": ".3rem .75rem"},
            ),
            rx.el.p(short_summary, class_name="hub-muted"),
            rx.el.div(
                *([rx.el.span(author_name)] if author_name is not None else []),
                rx.el.span(
                    rx.icon("star", size=14),
                    star_count,
                    rx.el.span(" stars", class_name="hub-visually-hidden"),
                ),
                rx.cond(
                    rating_empty,
                    rx.fragment(),
                    rx.el.span(rating_headline, " · ", rating_detail),
                ),
                class_name="hub-meta",
            ),
            class_name="hub-item-main",
        ),
        rx.el.div(
            rx.el.span(version, class_name="hub-chip mono outline"),
            rx.el.span(context_label, class_name="hub-small hub-muted"),
            class_name="hub-item-side",
        ),
        class_name="hub-item",
        **props,
    )


__all__ = ["contract_card", "contract_metadata_badge", "status_badge"]
