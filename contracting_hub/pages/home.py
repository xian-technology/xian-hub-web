"""Public landing page: find a package, or jump to a contract."""

from __future__ import annotations

import reflex as rx

from contracting_hub.components import app_shell
from contracting_hub.components.primitives import seal
from contracting_hub.pages.packages import catalog_results, catalog_search
from contracting_hub.states import AuthState
from contracting_hub.states.home import HomeState, Shelf, ShelfRow
from contracting_hub.states.packages import PackageState
from contracting_hub.utils.meta import (
    API_DOCS_ROUTE,
    BROWSE_ROUTE,
    HOME_ROUTE,
    HOME_TAGLINE,
    HOME_TITLE,
)

ROUTE = HOME_ROUTE
ON_LOAD = [AuthState.sync_auth_state, PackageState.load_catalog, HomeState.load_shelves]

API_ENDPOINTS = (
    ("/api/v1/packages?query=con_pairs", "Find the packages that include a contract"),
    ("/api/v1/packages/xian-dex", "Read a release with its deployment plan and hashes"),
    ("/api/v1/packages/xian-dex/releases/{version}/archive", "Download the pinned sources"),
)


def _release_picture() -> rx.Component:
    """Deal out the first package's contracts in the order they deploy."""
    package = PackageState.spotlight
    return rx.link(
        rx.el.ol(
            rx.foreach(
                package["contracts"].to(list[str])[:4],
                lambda name, index: rx.el.li(
                    rx.el.span(index + 1), rx.el.span(name), style={"--i": index}
                ),
            ),
        ),
        rx.el.div(
            rx.el.strong(package["title"]),
            rx.el.p(package["summary"]),
            rx.el.span(
                "Open release ",
                package["version"],
                rx.icon("arrow-right", size=17),
                class_name="hub-more",
            ),
            class_name="hub-release-front",
        ),
        seal(),
        href=package["href"].to(str),
        class_name="hub-release",
    )


def _hero() -> rx.Component:
    return rx.el.section(
        rx.el.div(
            rx.el.h1(HOME_TITLE),
            rx.el.p(HOME_TAGLINE, class_name="hub-lead"),
            catalog_search(),
        ),
        rx.cond(PackageState.spotlight, _release_picture()),
        class_name="hub-hero",
    )


def _shelf_row(row: ShelfRow) -> rx.Component:
    return rx.link(
        rx.el.b(row["name"]),
        rx.el.span(row["note"]),
        rx.el.code(row["contract"], class_name="hub-mono hub-muted"),
        href=row["href"],
        class_name="hub-shelf-row",
    )


def _shelf(shelf: Shelf) -> rx.Component:
    return rx.el.div(
        rx.el.h3(shelf["title"], class_name="hub-subtitle", style={"marginBottom": ".8rem"}),
        rx.foreach(shelf["rows"].to(list[ShelfRow]), _shelf_row),
    )


def _contract_shelves() -> rx.Component:
    return rx.el.section(
        rx.el.div(
            rx.el.h2("Contracts", class_name="hub-title"),
            rx.link(
                "Browse all contracts",
                rx.icon("arrow-right", size=16),
                href=BROWSE_ROUTE,
                class_name="hub-more",
            ),
            class_name="hub-toolbar",
        ),
        rx.el.div(rx.foreach(HomeState.shelves, _shelf), class_name="hub-shelves"),
        class_name="hub-stack",
        style={"--hub-gap": "1.5rem", "marginTop": "1.5rem"},
        custom_attrs={"data-testid": "home-contracts"},
    )


def _api_panel() -> rx.Component:
    return rx.el.section(
        rx.el.div(
            rx.el.h2("Use the catalog from your own tools", class_name="hub-title"),
            rx.el.p("The same releases, sources and hashes as JSON. No account or node needed."),
            rx.el.a(
                "Open the API reference",
                rx.icon("arrow-right", size=16),
                href=API_DOCS_ROUTE,
                class_name="hub-more",
            ),
        ),
        rx.el.ul(
            *[
                rx.el.li(rx.el.code(path, class_name="hub-mono"), rx.el.span(purpose))
                for path, purpose in API_ENDPOINTS
            ],
        ),
        class_name="hub-api",
        style={"marginTop": "1.5rem"},
    )


def index() -> rx.Component:
    """Render the homepage; a search puts its results first."""
    return app_shell(
        rx.el.div(
            rx.cond(
                PackageState.is_filtered,
                rx.el.section(
                    rx.el.h1("Packages", class_name="hub-page-title"),
                    catalog_search(),
                    class_name="hub-stack",
                    style={"--hub-gap": "1.25rem", "marginBottom": "2rem"},
                ),
                _hero(),
            ),
            catalog_results(),
            custom_attrs={"data-testid": "package-catalog"},
        ),
        rx.cond(~PackageState.is_filtered & (HomeState.shelves.length() > 0), _contract_shelves()),
        _api_panel(),
        section="packages",
    )
