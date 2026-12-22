"""Shared page-level loading and failure states."""

from __future__ import annotations

import reflex as rx

from contracting_hub.components.primitives import empty_state


def page_loading_state(*, title: str, body: str, test_id: str) -> rx.Component:
    """Hold the page's shape while its content loads and tell assistive tech what is coming."""
    return rx.box(
        rx.el.span(title, ". ", body, class_name="hub-visually-hidden"),
        *[rx.el.i() for _ in range(4)],
        class_name="hub-skeleton",
        custom_attrs={"data-testid": test_id, "role": "status"},
    )


def page_error_state(
    *,
    title: str,
    body: str,
    test_id: str,
    action: rx.Component | None = None,
) -> rx.Component:
    """Say what failed and offer a way on."""
    return rx.box(
        empty_state(title, body, action),
        custom_attrs={"data-testid": test_id, "role": "alert"},
    )


__all__ = ["page_error_state", "page_loading_state"]
