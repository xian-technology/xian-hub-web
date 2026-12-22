"""Public developer-profile page."""

from __future__ import annotations

import reflex as rx

from contracting_hub.components import (
    app_shell,
    contract_card,
    contract_metadata_badge,
    page_loading_state,
)
from contracting_hub.components.primitives import avatar, breadcrumbs, empty_state, link_button
from contracting_hub.states import AuthState, DeveloperProfileState
from contracting_hub.utils.meta import (
    BROWSE_ROUTE,
    DEVELOPER_LEADERBOARD_ROUTE,
    DEVELOPER_PROFILE_ROUTE,
)

ROUTE = DEVELOPER_PROFILE_ROUTE
ON_LOAD = [AuthState.sync_auth_state, DeveloperProfileState.load_page]


def _kpi(label: object, value: object, *, quiet: object = False) -> rx.Component:
    return rx.el.div(rx.el.dt(label), rx.el.dd(value, class_name=rx.cond(quiet, "quiet", "")))


def _profile_overview() -> rx.Component:
    state = DeveloperProfileState
    return rx.box(
        breadcrumbs(rx.link("Developers", href=DEVELOPER_LEADERBOARD_ROUTE), state.page_title),
        rx.el.div(
            avatar(state.avatar_fallback, size="4.5rem"),
            rx.el.div(
                rx.el.h1(state.page_title, class_name="hub-page-title"),
                rx.el.span(state.profile_secondary, class_name="hub-muted"),
            ),
            class_name="hub-person",
            style={"gap": "1.2rem"},
        ),
        rx.cond(state.has_bio, rx.el.p(state.bio, class_name="hub-lead")),
        rx.cond(
            state.has_profile_links,
            rx.el.div(
                rx.foreach(
                    state.profile_links,
                    lambda link: rx.link(
                        link["label"],
                        href=link["href"],
                        is_external=True,
                        class_name="hub-text-link",
                    ),
                ),
                class_name="hub-row",
            ),
        ),
        rx.el.dl(
            _kpi("Published contracts", state.published_contract_count_text),
            _kpi("Stars received", state.star_total_text),
            _kpi(
                rx.cond(state.rating_empty, "Rating", state.rating_detail),
                state.rating_headline,
                quiet=state.rating_empty,
            ),
            _kpi(
                rx.fragment("Actions, ", state.activity_window_label.to(str).lower()),
                state.recent_activity_count_text,
            ),
            class_name="hub-kpis",
            title=state.recent_activity_breakdown,
        ),
        class_name="hub-stack",
        style={"--hub-gap": "1.25rem"},
        custom_attrs={"data-testid": "developer-profile-overview"},
    )


def _authored_contract_card(card) -> rx.Component:
    return contract_card(
        display_name=card["display_name"],
        contract_name=card["contract_name"],
        short_summary=card["short_summary"],
        href=card["detail_href"],
        version=card["version_label"],
        star_count=card["star_count"],
        rating_headline=card["rating_headline"],
        rating_detail=card["rating_detail"],
        rating_empty=card["rating_empty"],
        context_label=card["updated_context"],
        badges=(
            rx.cond(card["featured"], contract_metadata_badge("Featured")),
            rx.cond(
                ~card["status_is_published"].bool(),
                contract_metadata_badge(card["status_label"], tone="warning"),
            ),
        ),
        custom_attrs={"data-testid": "developer-authored-contract-card"},
    )


def _authored_contracts_section() -> rx.Component:
    state = DeveloperProfileState
    return rx.box(
        rx.el.h2(state.authored_contract_count_label, class_name="hub-title"),
        rx.cond(
            state.has_authored_contracts,
            rx.el.div(
                rx.foreach(state.authored_contracts, _authored_contract_card),
                class_name="hub-list",
            ),
            empty_state(
                "Nothing published yet",
                "Contracts appear here once this developer's first one is public.",
                link_button("Browse contracts", BROWSE_ROUTE),
            ),
        ),
        class_name="hub-stack",
        style={"--hub-gap": "1rem"},
        custom_attrs={"data-testid": "developer-profile-contracts"},
    )


def _missing_state() -> rx.Component:
    return rx.box(
        empty_state(
            "Developer not found",
            "This profile does not exist, or the address may be wrong.",
            link_button("Show all developers", DEVELOPER_LEADERBOARD_ROUTE, primary=True),
        ),
        custom_attrs={"data-testid": "developer-profile-missing"},
    )


def index() -> rx.Component:
    """Render the public developer-profile page."""
    return app_shell(
        rx.box(
            rx.cond(
                DeveloperProfileState.is_ready,
                rx.el.div(
                    _profile_overview(),
                    _authored_contracts_section(),
                    class_name="hub-stack hub-rise",
                ),
                rx.cond(
                    DeveloperProfileState.is_missing,
                    _missing_state(),
                    page_loading_state(
                        title="Loading developer profile",
                        body="Reading their contracts and ratings.",
                        test_id="developer-profile-loading",
                    ),
                ),
            ),
            custom_attrs={"data-testid": "developer-profile-page"},
        ),
        section="developers",
    )


__all__ = ["ON_LOAD", "ROUTE", "index"]
