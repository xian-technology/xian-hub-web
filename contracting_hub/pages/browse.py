"""Public browse page for contract discovery."""

from __future__ import annotations

import reflex as rx

from contracting_hub.components import (
    app_shell,
    contract_card,
    contract_metadata_badge,
    page_error_state,
    page_loading_state,
)
from contracting_hub.components.primitives import (
    SUBMIT_ON_CHANGE,
    empty_state,
    field,
    link_button,
    select,
)
from contracting_hub.states import AuthState, BrowseState
from contracting_hub.utils.meta import BROWSE_ROUTE

ROUTE = BROWSE_ROUTE
ON_LOAD = [AuthState.sync_auth_state, BrowseState.load_page]

SORT_OPTIONS: tuple[tuple[str, str], ...] = (
    ("relevance", "Best match"),
    ("featured", "Featured"),
    ("newest", "Newest"),
    ("recently_updated", "Recently updated"),
    ("most_starred", "Most starred"),
    ("top_rated", "Top rated"),
    ("alphabetical", "Alphabetical"),
)


def _filter_select(label: str, name: str, value: rx.Var, *options: rx.Component) -> rx.Component:
    control_id = f"browse-{name}"
    return field(
        label,
        select(
            *options,
            control_id=control_id,
            name=name,
            default_value=value,
            custom_attrs=SUBMIT_ON_CHANGE,
        ),
        control_id=control_id,
    )


def _counted_options(options: rx.Var) -> rx.Component:
    return rx.foreach(
        options,
        lambda option: rx.el.option(
            option["label"], " (", option["count"], ")", value=option["value"]
        ),
    )


def _browse_filters() -> rx.Component:
    return rx.box(
        rx.form(
            rx.el.div(
                rx.icon("search", size=19),
                rx.el.input(
                    id="browse-query",
                    name="query",
                    type="search",
                    default_value=BrowseState.search_query,
                    placeholder="Search by name, author, tag or category",
                    custom_attrs={"aria-label": "Search contracts"},
                ),
                rx.el.button(
                    rx.icon("arrow-right", size=18),
                    rx.el.span("Search"),
                    type="submit",
                    class_name="hub-button primary",
                    custom_attrs={"aria-label": "Search"},
                ),
                class_name="hub-search",
            ),
            rx.el.div(
                _filter_select(
                    "Category",
                    "category",
                    BrowseState.selected_category,
                    rx.el.option("All categories", value=""),
                    _counted_options(BrowseState.category_options),
                ),
                _filter_select(
                    "Tag",
                    "tag",
                    BrowseState.selected_tag,
                    rx.el.option("All tags", value=""),
                    _counted_options(BrowseState.tag_options),
                ),
                _filter_select(
                    "Sort by",
                    "sort",
                    BrowseState.selected_sort,
                    *[rx.el.option(label, value=value) for value, label in SORT_OPTIONS],
                ),
                rx.el.button(
                    "Clear",
                    type="reset",
                    on_click=rx.redirect(BrowseState.clear_filters_href),
                    class_name="hub-button",
                    justify_self="start",
                ),
                class_name="hub-filters",
            ),
            on_submit=BrowseState.apply_filters,
            key=BrowseState.filter_form_key,
            class_name="hub-stack",
            style={"--hub-gap": "1rem"},
        ),
        custom_attrs={"data-testid": "browse-filters"},
    )


def _browse_result_card(card) -> rx.Component:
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
        context_label=card["updated_label"],
        author_name=card["author_name"],
        badges=(rx.cond(card["featured"], contract_metadata_badge("Featured")),),
        custom_attrs={"data-testid": "browse-result-card"},
    )


def _page_step(label: str, href: rx.Var[str]) -> rx.Component:
    return rx.cond(
        href != "",
        rx.link(label, href=href),
        rx.el.span(label, custom_attrs={"aria-disabled": "true"}),
    )


def _pagination_controls() -> rx.Component:
    return rx.el.nav(
        _page_step("Previous", BrowseState.previous_page_href),
        rx.foreach(
            BrowseState.pagination_links,
            lambda page: rx.cond(
                page["is_current"],
                rx.el.span(page["label"], custom_attrs={"aria-current": "page"}),
                rx.link(page["label"], href=page["href"]),
            ),
        ),
        _page_step("Next", BrowseState.next_page_href),
        class_name="hub-pages",
        custom_attrs={"aria-label": "Result pages"},
    )


def _results() -> rx.Component:
    return rx.box(
        rx.el.p(
            BrowseState.result_window_label,
            class_name="hub-small hub-muted",
            style={"marginBottom": ".75rem"},
            custom_attrs={"role": "status"},
        ),
        rx.cond(
            BrowseState.has_results,
            rx.fragment(
                rx.el.div(
                    rx.foreach(BrowseState.result_cards, _browse_result_card),
                    class_name="hub-list hub-rise",
                ),
                rx.cond(BrowseState.total_pages > 1, _pagination_controls()),
            ),
            empty_state(
                "No contracts found",
                BrowseState.empty_state_body,
                rx.cond(
                    BrowseState.has_active_filters,
                    link_button("Show all contracts", BrowseState.clear_filters_href),
                ),
            ),
        ),
        custom_attrs={"data-testid": "browse-results"},
    )


def _browse_results() -> rx.Component:
    return rx.cond(
        BrowseState.is_loading,
        page_loading_state(
            title="Loading contracts",
            body="Reading the public catalog.",
            test_id="browse-results-loading",
        ),
        rx.cond(
            BrowseState.has_load_error,
            page_error_state(
                title="Contracts could not be loaded",
                body=BrowseState.load_error_message,
                test_id="browse-results-error",
                action=link_button("Start over", BrowseState.clear_filters_href),
            ),
            _results(),
        ),
    )


def index() -> rx.Component:
    """Render the public browse page with URL-synced filters."""
    return app_shell(
        _browse_filters(),
        _browse_results(),
        page_title="Contracts",
        page_intro="Every published contract with its source, versions and lint results.",
        section="contracts",
    )


__all__ = ["ON_LOAD", "ROUTE", "index"]
