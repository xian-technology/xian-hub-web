"""Contract source-code viewer primitives."""

from __future__ import annotations

import reflex as rx

from contracting_hub.components.primitives import copy_event, empty_state


def code_panel(
    code: object,
    *,
    language: str,
    summary: tuple[rx.Component | object, ...],
    actions: tuple[rx.Component, ...] = (),
) -> rx.Component:
    """Render code on ink, with what it is on the left and what to do with it on the right."""
    return rx.el.div(
        rx.el.div(
            rx.el.div(*summary, class_name="hub-row"),
            rx.el.div(*actions, class_name="hub-row", style={"gap": ".25rem"}),
            class_name="hub-code-bar",
        ),
        rx.el.div(
            rx.code_block(
                code,
                language=language,
                theme=rx.code_block.themes.one_dark,
                show_line_numbers=True,
                custom_style={
                    "margin": "0",
                    "padding": "1rem 1.1rem",
                    "background": "transparent",
                    "fontSize": "0.86rem",
                    "lineHeight": "1.65",
                },
                code_tag_props={"style": {"fontFamily": "var(--hub-font-mono)"}},
            ),
            class_name="hub-code-scroll",
            tab_index=0,
            custom_attrs={"role": "region", "aria-label": f"{language.title()} code"},
        ),
        class_name="hub-code",
    )


def contract_source_viewer(
    *,
    source_code: object,
    source_download_url: object,
    source_download_filename: object,
    version_label: object,
    line_count_label: object,
    has_source_code: object,
    **props: object,
) -> rx.Component:
    """Render the selected version's Python source with copy and download actions."""
    return rx.box(
        rx.cond(
            has_source_code,
            code_panel(
                source_code,
                language="python",
                summary=(
                    rx.el.span(version_label, class_name="hub-mono"),
                    rx.el.span(line_count_label),
                ),
                actions=(
                    rx.el.button(
                        rx.icon("copy", size=15),
                        "Copy code",
                        type="button",
                        class_name="hub-button",
                        on_click=copy_event(source_code, "Source copied"),
                    ),
                    rx.el.button(
                        rx.icon("download", size=15),
                        "Download .py",
                        type="button",
                        class_name="hub-button",
                        on_click=rx.download(
                            data=source_download_url,
                            filename=source_download_filename,
                        ),
                    ),
                ),
            ),
            empty_state(
                "Source unavailable",
                "The selected public version does not currently expose a source snapshot.",
            ),
        ),
        **props,
    )


__all__ = ["code_panel", "contract_source_viewer"]
