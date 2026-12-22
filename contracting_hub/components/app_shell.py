"""Primary responsive application shell."""

from __future__ import annotations

from typing import Literal

import reflex as rx

from contracting_hub.components.primitives import avatar, link_button, seal
from contracting_hub.states import AuthState
from contracting_hub.utils.meta import (
    ADMIN_CONTRACTS_ROUTE,
    ADMIN_OPERATIONS_ROUTE,
    API_DOCS_ROUTE,
    APP_NAME,
    BROWSE_ROUTE,
    DEVELOPER_LEADERBOARD_ROUTE,
    DOCS_URL,
    GITHUB_URL,
    HOME_ROUTE,
    LOGIN_ROUTE,
    PROFILE_SETTINGS_ROUTE,
    REGISTER_ROUTE,
    SITE_URL,
)

Section = Literal["packages", "contracts", "developers", "admin", "account"]

MAIN_CONTENT_ID = "main-content"
PUBLIC_LINKS = (
    ("packages", "Packages", HOME_ROUTE),
    ("contracts", "Contracts", BROWSE_ROUTE),
    ("developers", "Developers", DEVELOPER_LEADERBOARD_ROUTE),
)
ADMIN_LINKS = (
    (ADMIN_CONTRACTS_ROUTE, "All contracts"),
    (ADMIN_OPERATIONS_ROUTE, "Catalog operations"),
)
EXTERNAL_LINKS = (
    ("Documentation", DOCS_URL),
    ("GitHub", GITHUB_URL),
    ("xian.technology", SITE_URL),
)


def _skip_to_content_button() -> rx.Component:
    """Render the keyboard-visible shortcut to the main content landmark."""
    return rx.el.button(
        "Skip to main content",
        type="button",
        class_name="hub-skip-link",
        on_click=[rx.scroll_to(MAIN_CONTENT_ID), rx.set_focus(MAIN_CONTENT_ID)],
        custom_attrs={"data-testid": "skip-to-content"},
    )


def _primary_navigation(section: Section | None) -> rx.Component:
    return rx.el.nav(
        *[
            rx.link(
                label,
                href=href,
                custom_attrs={"aria-current": "page"} if key == section else {},
            )
            for key, label, href in PUBLIC_LINKS
        ],
        class_name="hub-nav",
        custom_attrs={"aria-label": "Primary"},
    )


def _theme_toggle() -> rx.Component:
    return rx.el.button(
        rx.color_mode_cond(rx.icon("moon", size=18), rx.icon("sun", size=18)),
        type="button",
        class_name="hub-icon-button",
        on_click=rx.toggle_color_mode,
        custom_attrs={"aria-label": "Switch between light and dark"},
    )


def _menu_link(label: str, icon: str, href: str) -> rx.Component:
    return rx.menu.item(rx.icon(icon, size=16), label, on_select=rx.redirect(href))


def _account_menu(auth_state: type[AuthState]) -> rx.Component:
    """Render the signed-in visitor's own pages behind their name."""
    return rx.menu.root(
        rx.menu.trigger(
            rx.el.button(
                avatar(auth_state.current_identity_label.to(str)[:1].upper()),
                rx.el.span(auth_state.current_identity_label),
                rx.icon("chevron-down", size=15),
                type="button",
                class_name="hub-account",
                custom_attrs={"aria-label": "Account menu"},
            ),
        ),
        rx.menu.content(
            rx.cond(
                auth_state.has_current_identity_secondary,
                rx.el.div(auth_state.current_identity_secondary, class_name="hub-menu-label"),
            ),
            _menu_link("Profile settings", "user-round", PROFILE_SETTINGS_ROUTE),
            rx.cond(
                AuthState.is_admin,  # every guarded page loads AuthState first
                _menu_link("Admin workspace", "shield-check", ADMIN_CONTRACTS_ROUTE),
            ),
            rx.menu.separator(),
            rx.menu.item(
                rx.icon("log-out", size=16),
                "Log out",
                on_select=auth_state.logout_current_user,
            ),
            align="end",
            size="2",
        ),
    )


def _session_navigation(auth_state: type[AuthState]) -> rx.Component:
    """Render session-aware navigation controls inside the shell header."""
    return rx.el.nav(
        rx.cond(
            auth_state.is_authenticated,
            _account_menu(auth_state),
            rx.el.div(
                rx.link("Log in", href=LOGIN_ROUTE),
                link_button("Create account", REGISTER_ROUTE, custom_attrs={"data-wide": ""}),
                class_name="hub-nav",
                style={"alignItems": "center"},
            ),
        ),
        custom_attrs={"aria-label": "Account", "data-testid": "session-navigation"},
    )


def _admin_navigation(current: str | None) -> rx.Component:
    return rx.el.div(
        rx.el.nav(
            *[
                rx.link(
                    label,
                    href=href,
                    custom_attrs={"aria-current": "page"} if href == current else {},
                )
                for href, label in ADMIN_LINKS
            ],
            class_name="hub-nav hub-frame",
            custom_attrs={"aria-label": "Admin workspace"},
        ),
        class_name="hub-subbar",
    )


def _shell_header(
    auth_state: type[AuthState], section: Section | None, admin_route: str | None
) -> rx.Component:
    """Render the persistent application header."""
    return rx.el.header(
        rx.el.div(
            rx.link(seal(), rx.el.span(APP_NAME), href=HOME_ROUTE, class_name="hub-brand"),
            _primary_navigation(section),
            rx.el.div(_theme_toggle(), _session_navigation(auth_state), class_name="hub-tools"),
            class_name="hub-frame hub-bar",
        ),
        *([_admin_navigation(admin_route)] if section == "admin" else []),
        class_name="hub-header",
    )


def _shell_footer() -> rx.Component:
    """Render the shared shell footer."""
    return rx.el.footer(
        rx.el.div(
            rx.el.span("Xian products and smart contracts"),
            rx.el.nav(
                # The API shares this origin but not this router, so it needs a full page load.
                rx.el.a("Catalog API", href=API_DOCS_ROUTE),
                *[rx.link(label, href=href, is_external=True) for label, href in EXTERNAL_LINKS],
                custom_attrs={"aria-label": "Footer"},
            ),
            class_name="hub-frame",
        ),
        class_name="hub-footer",
    )


def _page_intro(title: object, intro: object | None) -> rx.Component:
    return rx.el.div(
        rx.el.h1(title, class_name="hub-page-title"),
        *([rx.el.p(intro, class_name="hub-lead")] if intro is not None else []),
        class_name="hub-stack",
        style={"--hub-gap": ".75rem"},
    )


def app_shell(
    *children: rx.Component,
    page_title: object | None = None,
    page_intro: object | None = None,
    section: Section | None = None,
    admin_route: str | None = None,
    auth_state: type[AuthState] = AuthState,
) -> rx.Component:
    """Wrap page content in the shared responsive shell."""
    return rx.box(
        _skip_to_content_button(),
        _shell_header(auth_state, section, admin_route),
        rx.el.main(
            rx.el.div(
                *([_page_intro(page_title, page_intro)] if page_title is not None else []),
                *children,
                class_name="hub-frame hub-stack hub-rise",
            ),
            class_name="hub-main",
            id=MAIN_CONTENT_ID,
            tab_index=-1,
        ),
        _shell_footer(),
        class_name="hub-shell",
        custom_attrs={"data-testid": "app-shell"},
    )


__all__ = ["app_shell"]
