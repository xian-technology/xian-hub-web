"""Public developer leaderboard page."""

from __future__ import annotations

import reflex as rx

from contracting_hub.components import app_shell, page_error_state, page_loading_state
from contracting_hub.components.primitives import (
    SUBMIT_ON_CHANGE,
    avatar,
    empty_state,
    field,
    link_button,
    select,
)
from contracting_hub.states import AuthState, DeveloperLeaderboardState
from contracting_hub.utils.meta import DEVELOPER_LEADERBOARD_ROUTE

ROUTE = DEVELOPER_LEADERBOARD_ROUTE
ON_LOAD = [AuthState.sync_auth_state, DeveloperLeaderboardState.load_page]

SORT_OPTIONS: tuple[tuple[str, str], ...] = (
    ("star_total", "Most starred"),
    ("weighted_rating", "Top rated"),
    ("contract_count", "Most contracts"),
    ("recent_activity", "Recent activity"),
)
TIMEFRAME_OPTIONS: tuple[tuple[str, str], ...] = (
    ("all_time", "All time"),
    ("recent", "Recent only"),
)
WINDOW_OPTIONS: tuple[tuple[str, str], ...] = (
    ("30", "30 days"),
    ("90", "90 days"),
    ("180", "180 days"),
    ("365", "365 days"),
)


def _filter_select(
    label: str, name: str, value: rx.Var, options: tuple[tuple[str, str], ...]
) -> rx.Component:
    control_id = f"leaderboard-{name}"
    return field(
        label,
        select(
            *[rx.el.option(text, value=option) for option, text in options],
            control_id=control_id,
            name=name,
            default_value=value,
            custom_attrs=SUBMIT_ON_CHANGE,
        ),
        control_id=control_id,
    )


def _leaderboard_filters() -> rx.Component:
    state = DeveloperLeaderboardState
    return rx.box(
        rx.form(
            _filter_select("Rank by", "sort", state.selected_sort, SORT_OPTIONS),
            _filter_select("Period", "timeframe", state.selected_timeframe, TIMEFRAME_OPTIONS),
            _filter_select(
                "Recent means the last", "window", state.selected_window_days, WINDOW_OPTIONS
            ),
            rx.el.button(
                "Reset",
                type="reset",
                class_name="hub-button",
                on_click=rx.redirect(state.clear_filters_href),
            ),
            on_submit=state.apply_filters,
            key=state.filter_form_key,
            class_name="hub-filters",
        ),
        custom_attrs={"data-testid": "developer-leaderboard-filters"},
    )


def _metric(label: object, *value: object) -> rx.Component:
    return rx.el.div(
        rx.el.span(label, class_name="hub-cell-label"), rx.el.b(*value), class_name="hub-cell"
    )


def _leaderboard_row(entry) -> rx.Component:
    return rx.el.div(
        rx.el.span(entry["rank_label"], class_name="hub-rank"),
        rx.el.div(
            avatar(entry["avatar_fallback"], size="2.6rem"),
            rx.el.div(
                rx.el.div(
                    rx.link(
                        entry["display_name"],
                        href=entry["profile_href"].to(str),
                        class_name="hub-item-link",
                    )
                ),
                rx.el.span(entry["username_label"], class_name="hub-small hub-muted"),
            ),
            class_name="hub-person",
        ),
        rx.icon("chevron-right", size=18, class_name="hub-muted hub-board-go"),
        _metric(entry["contracts_label"], entry["contracts_value"]),
        _metric(entry["stars_label"], entry["stars_value"]),
        _metric("Rating", rx.cond(entry["rating_empty"], "–", entry["rating_headline"])),
        _metric("Recent activity", entry["recent_activity_value"]),
        class_name="hub-board-row",
        title=entry["recent_activity_breakdown"],
        custom_attrs={"data-testid": "developer-leaderboard-card"},
    )


def _leaderboard_head() -> rx.Component:
    first = DeveloperLeaderboardState.leaderboard_entries[0]
    return rx.el.div(
        rx.el.span("Rank"),
        rx.el.span("Developer"),
        rx.el.span(first["contracts_label"]),
        rx.el.span(first["stars_label"]),
        rx.el.span("Rating"),
        rx.el.span(DeveloperLeaderboardState.activity_window_label),
        rx.el.span(style={"width": "18px"}),
        class_name="hub-board-row head",
        custom_attrs={"aria-hidden": "true"},
    )


def _results() -> rx.Component:
    state = DeveloperLeaderboardState
    return rx.box(
        rx.el.p(
            state.developer_count_label,
            class_name="hub-small hub-muted",
            style={"marginBottom": ".75rem"},
            custom_attrs={"role": "status"},
        ),
        rx.cond(
            state.has_entries,
            rx.el.div(
                _leaderboard_head(),
                rx.foreach(state.leaderboard_entries, _leaderboard_row),
                class_name="hub-board hub-rise",
            ),
            rx.box(
                empty_state(
                    "No ranked developers yet",
                    "Developers appear here once they publish a public contract.",
                ),
                custom_attrs={"data-testid": "developer-leaderboard-empty"},
            ),
        ),
        custom_attrs={"data-testid": "developer-leaderboard-results"},
    )


def _leaderboard_results() -> rx.Component:
    return rx.cond(
        DeveloperLeaderboardState.is_loading,
        page_loading_state(
            title="Loading developers",
            body="Reading contracts, stars and ratings.",
            test_id="developer-leaderboard-loading",
        ),
        rx.cond(
            DeveloperLeaderboardState.has_load_error,
            page_error_state(
                title="Developers could not be loaded",
                body=DeveloperLeaderboardState.load_error_message,
                test_id="developer-leaderboard-error",
                action=link_button("Start over", DeveloperLeaderboardState.clear_filters_href),
            ),
            _results(),
        ),
    )


def index() -> rx.Component:
    """Render the public developer leaderboard."""
    return app_shell(
        rx.box(
            _leaderboard_filters(),
            _leaderboard_results(),
            class_name="hub-stack",
            custom_attrs={"data-testid": "developer-leaderboard-page"},
        ),
        page_title="Developers",
        page_intro="The people behind the contracts, ranked by what others star and rate.",
        section="developers",
    )


__all__ = ["ON_LOAD", "ROUTE", "index"]
