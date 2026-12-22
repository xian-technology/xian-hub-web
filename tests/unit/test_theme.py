import re
from pathlib import Path

from contracting_hub import theme

ASSETS = Path(__file__).parents[2] / "assets"


def test_the_stylesheet_ships_with_every_token_and_file_it_uses() -> None:
    css = "".join((ASSETS / sheet.lstrip("/")).read_text() for sheet in theme.APP_STYLESHEETS)

    assert set(re.findall(r"var\((--hub-[\w-]+)", css)) <= set(
        re.findall(r"(--hub-[\w-]+)\s*:", css)
    ) | {"--hub-gap"}
    for url in re.findall(r"url\((/[^)]+)\)", css):
        assert (ASSETS / url.lstrip("/")).is_file(), url


def test_dark_mode_restates_every_colour() -> None:
    css = (ASSETS / "hub.css").read_text()
    light, dark = (
        set(
            re.findall(
                r"(--hub-color-[\w-]+):", css[css.index(start) : css.index("}", css.index(start))]
            )
        )
        for start in (":root {", ".dark {")
    )

    assert light == dark
