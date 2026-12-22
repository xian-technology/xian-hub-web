from __future__ import annotations

import pytest

from contracting_hub.utils.meta import APP_NAME, HOME_TAGLINE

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

    return text_fragments


def _collect_props(node: dict[str, object]) -> list[str]:
    props_values: list[str] = []
    stack: list[object] = [node]
    while stack:
        current = stack.pop()
        if not isinstance(current, dict):
            continue

        props = current.get("props")
        if isinstance(props, list):
            props_values.extend(str(prop) for prop in props)

        stack.extend(reversed(current.get("children", [])))
        false_value = current.get("false_value")
        true_value = current.get("true_value")
        if false_value is not None:
            stack.append(false_value)
        if true_value is not None:
            stack.append(true_value)

    return props_values


def test_app_module_exports_reflex_app(app_module: dict[str, object]) -> None:
    assert app_module["app"] is not None
    assert app_module["app"].theme is not None
    assert app_module["app"].stylesheets == ["/hub.css"]


def test_home_page_uses_the_shared_shell(app_module: dict[str, object]) -> None:
    rendered = app_module["index"]().render()
    rendered_text = _rendered_text(rendered)
    rendered_props = _collect_props(rendered)

    assert rendered["name"] == "RadixThemesBox"
    assert '"data-testid":"app-shell"' in rendered["props"]
    assert any('"data-testid":"skip-to-content"' in prop for prop in rendered_props)
    assert any('id:"main-content"' in prop for prop in rendered_props)
    assert any('"aria-label":"Primary"' in prop for prop in rendered_props)
    assert any('"aria-label":"Account"' in prop for prop in rendered_props)
    assert APP_NAME in rendered_text
    assert HOME_TAGLINE in repr(rendered)
    assert "Xian products and smart contracts" in rendered_text


def test_package_discovery_and_release_routes(app_module):
    assert "/packages/[slug]" in {route for route, *_ in app_module["PAGES"]}
    assert "Packages" in _rendered_text(app_module["index"]().render())
