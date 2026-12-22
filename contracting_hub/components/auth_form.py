"""The one layout shared by the login and registration pages."""

from __future__ import annotations

import reflex as rx

from contracting_hub.components.app_shell import app_shell
from contracting_hub.components.primitives import field, message_banner, seal, text_input


def auth_field(
    *,
    form: str,
    label: str,
    name: str,
    error: object | None = None,
    input_type: str = "text",
    autocomplete: str,
    required: bool = True,
    helper: str | None = None,
) -> rx.Component:
    """Render one credential field that password managers can recognise."""
    control_id = f"{form}-{name}"
    return field(
        label,
        text_input(
            control_id=control_id,
            name=name,
            type=input_type,
            required=required,
            auto_complete=autocomplete,
            helper=helper,
            error=error,
        ),
        control_id=control_id,
        helper=helper,
        error=error,
    )


def auth_page(
    *fields: rx.Component,
    form: str,
    title: str,
    intro: str,
    submit_label: str,
    error: object,
    on_submit: object,
    switch_prompt: str,
    switch_label: str,
    switch_href: str,
) -> rx.Component:
    """Render one focused form and the way to the other one."""
    title_id = f"{form}-form-title"
    return app_shell(
        rx.box(
            rx.el.div(
                seal(),
                rx.el.h1(title, id=title_id, class_name="hub-page-title"),
                rx.el.p(intro, class_name="hub-muted"),
                class_name="hub-stack",
                style={"--hub-gap": ".9rem"},
            ),
            message_banner(error, tone="error"),
            rx.form(
                *fields,
                rx.el.button(submit_label, type="submit", class_name="hub-button primary"),
                on_submit=on_submit,
                custom_attrs={"aria-labelledby": title_id, "data-testid": f"{form}-form"},
            ),
            rx.el.p(
                switch_prompt,
                " ",
                rx.link(switch_label, href=switch_href, class_name="hub-text-link"),
                class_name="hub-muted",
            ),
            class_name="hub-auth",
            custom_attrs={"data-testid": f"{form}-page"},
        ),
        section="account",
    )


__all__ = ["auth_field", "auth_page"]
