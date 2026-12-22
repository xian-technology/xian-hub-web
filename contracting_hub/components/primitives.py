"""Small building blocks shared by every hub page. Their look lives in assets/hub.css."""

from __future__ import annotations

from collections.abc import Callable
from functools import partial
from typing import Literal

import reflex as rx

XIAN_MARK = (
    "M11 0L65.5 0L115 77.5L119.5 76L167 0L222.5 0L152.5 115L153.5 120.5L220.5 224L220.5 248.5"
    "L219 252.5L214 255.5L54.5 310.5L48.5 313.5L48 317.5L51.5 320L140.5 349L141.5 334L143 332.5"
    "L185.5 305.5L188.5 305L189.5 365L225.5 377.5L229.5 376.5L229.5 0L276 0L277 204L385 352.5"
    "L387.5 354L387.5 190.5L389 189L434.5 189.5L433.5 427.5L385 427.5L382.5 426L278 279L276.5 279"
    "L276.5 426L275 427.5L230 427.5L190 414.5L189 440L175.5 439.5L143.5 428L141.5 425L140.5 396.5"
    "L18 353.5L3 346.5L0 336L0 290L3.5 280.5L154 228.5L160.5 224.5L159 219.5L119 157L114.5 155.5"
    "L71 224L66 229.5L57 231.5L9.5 231L15.5 219L80.5 118L79 109.5Z"
)

_DECORATIVE = {"aria-hidden": "true"}

# Native form submission keeps the filter URL as the only record of a choice.
SUBMIT_ON_CHANGE = {"onChange": rx.Var("(event) => event.target.form.requestSubmit()")}


def seal() -> rx.Component:
    """Render the Xian mark stamped out of red."""
    return rx.el.span(
        rx.el.svg(rx.el.path(d=XIAN_MARK), view_box="0 0 435 440", custom_attrs=_DECORATIVE),
        class_name="hub-seal",
    )


def link_button(
    label: object,
    href: object,
    *,
    icon: str | None = None,
    primary: bool = False,
    external: bool = False,
    **props: object,
) -> rx.Component:
    """Render a link that looks like a button."""
    return rx.link(
        *([rx.icon(icon, size=17)] if icon else []),
        label,
        href=href,
        is_external=external,
        class_name="hub-button primary" if primary else "hub-button",
        **props,
    )


def copy_event(value: object, message: str) -> list[rx.event.EventSpec]:
    """Copy a value and say so."""
    return [rx.set_clipboard(value), rx.toast.success(message)]


def digest(value: object, *, name: str) -> rx.Component:
    """Render a long hash as a short prefix that copies the full value."""
    text = rx.Var.create(value).to(str)
    return rx.el.button(
        text[:12],
        "…",
        rx.icon("copy", size=13),
        type="button",
        title=text,
        class_name="hub-digest",
        on_click=copy_event(value, f"{name} copied"),
        custom_attrs={"aria-label": f"Copy {name}"},
    )


def fact(label: str, *value: object) -> rx.Component:
    """Render one name and value inside a facts list."""
    return rx.el.div(rx.el.dt(label), rx.el.dd(*value))


def facts(*children: rx.Component) -> rx.Component:
    return rx.el.dl(*children, class_name="hub-facts")


def avatar(initials: object, *, size: str = "2.1rem") -> rx.Component:
    """Render a person's initials next to their written name."""
    return rx.el.span(
        initials, class_name="hub-avatar", style={"--size": size}, custom_attrs=_DECORATIVE
    )


def breadcrumbs(*trail: rx.Component | object) -> rx.Component:
    """Render the path back to the lists this page belongs to."""
    parts: list[object] = []
    for step in trail:
        if parts:
            parts.append(rx.icon("chevron-right", size=14, custom_attrs=_DECORATIVE))
        parts.append(step)
    return rx.el.nav(*parts, class_name="hub-crumbs", custom_attrs={"aria-label": "Breadcrumb"})


def empty_state(title: object, body: object, action: rx.Component | None = None) -> rx.Component:
    """Explain why a list is empty and what to do next."""
    return rx.box(
        rx.el.h3(title, class_name="hub-subtitle"),
        rx.el.p(body),
        *([action] if action is not None else []),
        class_name="hub-empty",
    )


def message_banner(
    message: object, *, tone: Literal["success", "error"], test_id: str | None = None
) -> rx.Component:
    """Announce the result of an action; render nothing without a message."""
    error = tone == "error"
    return rx.cond(
        message != "",
        rx.el.div(
            message,
            class_name="hub-banner error" if error else "hub-banner",
            custom_attrs={
                "role": "alert" if error else "status",
                "aria-live": "assertive" if error else "polite",
                **({"data-testid": test_id} if test_id else {}),
            },
        ),
    )


def field(
    label: str,
    control: rx.Component,
    *,
    control_id: str,
    helper: str | None = None,
    error: object | None = None,
) -> rx.Component:
    """Label one form control, with optional help and a live error."""
    children = [rx.el.label(label, html_for=control_id), control]
    if helper is not None:
        children.append(
            rx.el.span(helper, id=f"{control_id}-helper", class_name="hub-small hub-muted")
        )
    if error is not None:
        children.append(
            rx.cond(
                error != "",
                rx.el.span(
                    error,
                    id=f"{control_id}-error",
                    class_name="hub-field-error",
                    custom_attrs={"role": "alert"},
                ),
            )
        )
    return rx.el.div(*children, class_name="hub-field")


def _control(
    element,
    *children: rx.Component,
    control_id: str,
    name: str,
    helper: str | None = None,
    error: object | None = None,
    custom_attrs: dict[str, object] | None = None,
    **props: object,
) -> rx.Component:
    """Render one form control that points at the help and error of its `field`."""
    attrs = dict(custom_attrs or {})
    described = [f"{control_id}-helper"] if helper is not None else []
    if error is not None:
        described.append(f"{control_id}-error")
        attrs["aria-invalid"] = error != ""
    if described:
        attrs["aria-describedby"] = " ".join(described)
    return element(
        *children,
        id=control_id,
        name=name,
        class_name="hub-control",
        custom_attrs=attrs,
        **props,
    )


text_input = partial(_control, rx.el.input)
text_area = partial(_control, rx.el.textarea)
select = partial(_control, rx.el.select)


def bound_field(
    state: type[rx.State],
    label: str,
    name: str,
    *options: rx.Component,
    form: str = "admin",
    value: str | None = None,
    on_change: object | None = None,
    control: Callable[..., rx.Component] = text_input,
    helper: str | None = None,
    error: object | None = None,
    **props: object,
) -> rx.Component:
    """Render one labelled control that a state variable owns.

    The variable is `{name}_value` with a `set_{name}_value` handler unless said otherwise.
    """
    variable = value or f"{name}_value"
    control_id = f"{form}-{name.replace('_', '-')}"
    return field(
        label,
        control(
            *options,
            control_id=control_id,
            name=name,
            value=getattr(state, variable),
            on_change=on_change or getattr(state, f"set_{variable}"),
            helper=helper,
            error=error,
            **props,
        ),
        control_id=control_id,
        helper=helper,
        error=error,
    )


__all__ = [
    "SUBMIT_ON_CHANGE",
    "avatar",
    "bound_field",
    "breadcrumbs",
    "copy_event",
    "digest",
    "empty_state",
    "fact",
    "facts",
    "field",
    "link_button",
    "message_banner",
    "seal",
    "select",
    "text_area",
    "text_input",
]
