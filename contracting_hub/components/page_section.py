"""Shared page-level layout primitives."""

import reflex as rx


def page_section(*children: rx.Component, **props: object) -> rx.Component:
    """Group related content on one bordered surface."""
    return rx.box(*children, class_name="hub-panel", width="100%", **props)
