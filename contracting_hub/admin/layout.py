"""The frame and form parts shared by every admin page."""

from __future__ import annotations

import reflex as rx

from contracting_hub.components import (
    app_shell,
    once_loaded,
    page_error_state,
    page_loading_state,
    status_badge,
)
from contracting_hub.components.primitives import empty_state, link_button
from contracting_hub.utils.meta import ADMIN_CONTRACTS_ROUTE


def admin_page(
    *content: rx.Component,
    state: type[rx.State],
    test_id: str,
    title: object,
    intro: object,
    subject: str,
    loading: str,
    route: str = ADMIN_CONTRACTS_ROUTE,
) -> rx.Component:
    """Render one admin page once its state has loaded, or say why it could not."""
    return app_shell(
        rx.box(
            once_loaded(
                rx.cond(
                    state.has_load_error,
                    page_error_state(
                        title=f"Could not load {subject}",
                        body=state.load_error_message,
                        test_id=f"{test_id}-error",
                        action=link_button("Try again", route),
                    ),
                    rx.el.div(*content, class_name="hub-stack hub-rise"),
                ),
                page_loading_state(
                    title=f"Loading {subject}", body=loading, test_id=f"{test_id}-loading"
                ),
            ),
            custom_attrs={"data-testid": f"{test_id}-page"},
        ),
        page_title=title,
        page_intro=intro,
        section="admin",
        admin_route=route,
        auth_state=state,
    )


def contract_workspace(
    *content: rx.Component, state: type[rx.State], current: str, hrefs: dict[str, object]
) -> rx.Component:
    """Render one contract's details, versions or relations with the way to the other two.

    An empty href hides its tab, because a contract that was never saved has neither.
    """
    tabs = [
        rx.el.span(label, custom_attrs={"aria-current": "page"})
        if label == current
        else rx.cond(hrefs[label], rx.link(label, href=hrefs[label]))
        for label in ("Details", "Versions", "Relations")
    ]
    return rx.cond(
        state.show_missing_contract_state,
        empty_state(
            "Contract not found",
            state.load_error_message,
            link_button("Show all contracts", ADMIN_CONTRACTS_ROUTE, primary=True),
        ),
        rx.el.div(
            rx.cond(
                next(iter(hrefs.values())),
                rx.el.div(
                    rx.el.nav(
                        *tabs,
                        class_name="hub-nav",
                        custom_attrs={"aria-label": "Contract workspace"},
                    ),
                    rx.cond(
                        state.has_public_detail,
                        link_button("View public page", state.public_detail_href),
                    ),
                    class_name="hub-toolbar",
                ),
            ),
            *content,
            class_name="hub-stack",
            style={"--hub-gap": "1.25rem"},
        ),
    )


def contract_facts(state: type[rx.State], name: object, *facts: object) -> rx.Component:
    """Render the managed contract's name, publication state and latest public version."""
    return rx.el.div(
        rx.el.code(name, class_name="hub-mono"),
        status_badge(state.contract_status_label, state.contract_status_color_scheme),
        rx.el.span("Latest public version: ", state.latest_public_version_label),
        *[rx.el.span(value) for value in facts],
        class_name="hub-meta",
    )


def admin_section(
    title: object, *children: rx.Component, note: object | None = None, test_id: str | None = None
) -> rx.Component:
    """Group one job on a titled panel."""
    return rx.box(
        rx.el.div(
            rx.el.h2(title, class_name="hub-title"),
            *([rx.el.p(note, class_name="hub-muted")] if note is not None else []),
        ),
        *children,
        class_name="hub-panel hub-stack",
        style={"--hub-gap": "1.1rem"},
        custom_attrs={"data-testid": test_id} if test_id else {},
    )


def row_button(label: str, on_click: object, *, danger: bool = False) -> rx.Component:
    """Render one compact action inside a list row."""
    return rx.el.button(
        label,
        type="button",
        class_name="hub-button small danger" if danger else "hub-button small",
        on_click=on_click,
    )


def delete_button(name: object, on_confirm: object) -> rx.Component:
    """Ask before removing something that cannot be brought back."""
    return rx.alert_dialog.root(
        rx.alert_dialog.trigger(
            rx.el.button("Delete", type="button", class_name="hub-button small danger")
        ),
        rx.alert_dialog.content(
            rx.alert_dialog.title("Delete ", name, "?"),
            rx.alert_dialog.description("This cannot be undone."),
            rx.el.div(
                rx.alert_dialog.cancel(
                    rx.el.button("Keep it", type="button", class_name="hub-button")
                ),
                rx.alert_dialog.action(
                    rx.el.button(
                        "Delete",
                        type="button",
                        class_name="hub-button danger",
                        on_click=on_confirm,
                    )
                ),
                class_name="hub-row",
                style={"justifyContent": "flex-end", "marginTop": "1.5rem"},
            ),
            max_width="26rem",
        ),
    )


__all__ = [
    "admin_page",
    "admin_section",
    "contract_facts",
    "contract_workspace",
    "delete_button",
    "row_button",
]
