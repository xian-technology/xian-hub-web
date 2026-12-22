"""Version-diff primitives for public contract pages."""

from __future__ import annotations

import reflex as rx

from contracting_hub.components.contract_code_viewer import code_panel
from contracting_hub.components.primitives import empty_state


def contract_version_diff_viewer(
    *,
    selected_version: object,
    previous_version: object,
    has_previous_version: object,
    has_diff_content: object,
    added_lines_label: object,
    removed_lines_label: object,
    unified_diff: object,
    **props: object,
) -> rx.Component:
    """Render one unified public diff against the previous visible release."""
    return rx.box(
        rx.cond(
            has_previous_version,
            rx.cond(
                has_diff_content,
                code_panel(
                    unified_diff,
                    language="diff",
                    summary=(
                        rx.el.span(
                            previous_version, " → ", selected_version, class_name="hub-mono"
                        ),
                        rx.el.span(added_lines_label, class_name="hub-added"),
                        rx.el.span(removed_lines_label, class_name="hub-removed"),
                    ),
                ),
                empty_state(
                    "No source changes",
                    rx.fragment(
                        "Versions ",
                        previous_version,
                        " and ",
                        selected_version,
                        " have the same source.",
                    ),
                ),
            ),
            empty_state(
                "First public release",
                rx.fragment(
                    "Version ", selected_version, " has no earlier public version to compare with."
                ),
            ),
        ),
        **props,
    )


__all__ = ["contract_version_diff_viewer"]
