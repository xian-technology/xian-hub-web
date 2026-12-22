from __future__ import annotations

import pytest

from contracting_hub.components import (
    contract_card,
    contract_metadata_badge,
)

pytestmark = pytest.mark.smoke


def _rendered_text(node: dict[str, object]) -> list[str]:
    text_fragments: list[str] = []
    stack: list[object] = [node]
    while stack:
        current = stack.pop()
        if not isinstance(current, dict):
            continue

        contents = current.get("contents")
        if isinstance(contents, str):
            text_fragments.append(contents.strip('"'))

        stack.extend(reversed(current.get("children", [])))
        false_value = current.get("false_value")
        true_value = current.get("true_value")
        if false_value is not None:
            stack.append(false_value)
        if true_value is not None:
            stack.append(true_value)

    return text_fragments


def test_contract_card_names_the_contract_its_release_and_its_reception() -> None:
    rendered = contract_card(
        display_name="Escrow Vault",
        contract_name="con_escrow_vault",
        short_summary="Escrow and settlement primitives for Xian treasury flows.",
        href="/contracts/escrow-vault",
        version="1.2.0",
        star_count="41",
        rating_headline="4.8 avg",
        rating_detail="12 ratings",
        rating_empty=False,
        context_label="Updated Mar 9, 2026",
        author_name="Avery",
        badges=(contract_metadata_badge("Deprecated", tone="warning"),),
        custom_attrs={"data-testid": "contract-card"},
    ).render()
    rendered_text = _rendered_text(rendered)

    assert rendered["name"] == "RadixThemesBox"
    assert '"data-testid":"contract-card"' in rendered["props"]
    assert "/contracts/escrow-vault" in repr(rendered)
    for text in (
        "Escrow Vault",
        "con_escrow_vault",
        "1.2.0",
        "41",
        "4.8 avg",
        "12 ratings",
        "Avery",
        "Deprecated",
        "Updated Mar 9, 2026",
    ):
        assert text in rendered_text
