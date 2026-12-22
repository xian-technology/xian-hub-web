"""Version-history and changelog primitives for public contract pages."""

from __future__ import annotations

import reflex as rx

from contracting_hub.components.contract_catalog import contract_metadata_badge, status_badge


def contract_version_history(
    *,
    versions: object,
    selected_version: object,
    selected_version_published_label: object,
    selected_version_changelog: object,
    has_selected_version_changelog: object,
    selected_version_is_latest_public: object,
    **props: object,
) -> rx.Component:
    """Render the public versions beside the selected one's release notes."""
    return rx.box(
        rx.el.nav(
            rx.foreach(versions, _version_link),
            custom_attrs={"aria-label": "Public versions"},
        ),
        rx.el.section(
            rx.el.div(
                rx.el.h2("Release notes for ", selected_version, class_name="hub-subtitle"),
                rx.cond(
                    selected_version_is_latest_public,
                    contract_metadata_badge("Latest", tone="success"),
                    contract_metadata_badge("Older version"),
                ),
                class_name="hub-row",
            ),
            rx.el.p(
                "Published ", selected_version_published_label, class_name="hub-small hub-muted"
            ),
            rx.cond(
                has_selected_version_changelog,
                rx.el.p(selected_version_changelog, white_space="pre-wrap"),
                rx.el.p("The author published no notes for this version.", class_name="hub-muted"),
            ),
            class_name="hub-panel hub-stack",
            style={"--hub-gap": ".6rem"},
        ),
        class_name="hub-versions",
        **props,
    )


def _version_link(version: object) -> rx.Component:
    return rx.link(
        rx.el.b(version["semantic_version"], class_name="hub-mono"),
        rx.el.div(
            rx.cond(version["is_latest_public"], contract_metadata_badge("Latest", tone="success")),
            rx.cond(
                version["status_label"] != "Published",
                status_badge(version["status_label"], version["status_color_scheme"]),
            ),
            class_name="hub-row",
        ),
        rx.el.span(version["published_label"], class_name="hub-small hub-muted"),
        href=version["href"].to(str),
        class_name="hub-version",
        custom_attrs={"aria-current": rx.cond(version["is_selected"], "true", "false")},
    )


__all__ = ["contract_version_history"]
