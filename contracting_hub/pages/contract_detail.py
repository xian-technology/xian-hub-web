"""Public contract-detail page: the source first, everything about it one tab away."""

from __future__ import annotations

import reflex as rx

from contracting_hub.components import (
    app_shell,
    contract_lint_results_panel,
    contract_metadata_badge,
    contract_related_contracts,
    contract_source_viewer,
    contract_version_diff_viewer,
    contract_version_history,
    page_loading_state,
    status_badge,
)
from contracting_hub.components.primitives import (
    avatar,
    breadcrumbs,
    empty_state,
    fact,
    facts,
    link_button,
    message_banner,
)
from contracting_hub.states import AuthState, ContractDetailState
from contracting_hub.utils.meta import BROWSE_ROUTE, CONTRACT_DETAIL_ROUTE

ROUTE = CONTRACT_DETAIL_ROUTE
ON_LOAD = [AuthState.sync_auth_state, ContractDetailState.load_page]


def _status_unless_published(label: rx.Var, color_scheme: rx.Var) -> rx.Component:
    """Published is what visitors expect here, so only an exception earns a badge."""
    return rx.cond(label != "Published", status_badge(label, color_scheme))


def _header() -> rx.Component:
    state = ContractDetailState
    return rx.el.header(
        breadcrumbs(rx.link("Contracts", href=BROWSE_ROUTE), state.display_name),
        rx.el.div(
            rx.el.h1(state.display_name, class_name="hub-page-title"),
            rx.el.code(state.contract_name, class_name="hub-chip mono"),
            _status_unless_published(
                state.contract_status_label, state.contract_status_color_scheme
            ),
            rx.cond(state.featured, contract_metadata_badge("Featured")),
            class_name="hub-row",
        ),
        rx.el.p(state.short_summary, class_name="hub-lead"),
        rx.cond(
            state.long_description != state.short_summary,
            rx.el.p(state.long_description, max_width="46rem", white_space="pre-wrap"),
        ),
        rx.el.div(
            rx.el.span(
                "Version ",
                rx.el.b(state.version_label, class_name="hub-mono"),
                _status_unless_published(
                    state.version_status_label, state.version_status_color_scheme
                ),
            ),
            rx.el.span("Published ", state.published_label),
            rx.el.span(rx.icon("star", size=15), state.star_total_label),
            rx.el.span(
                state.rating_headline,
                rx.cond(state.rating_empty, "", rx.fragment(" · ", state.rating_detail)),
            ),
            class_name="hub-meta",
        ),
        class_name="hub-stack",
        style={"--hub-gap": ".9rem"},
        custom_attrs={"data-testid": "contract-detail-header"},
    )


def _tab(label: str, value: str, *extra: rx.Component | object) -> rx.Component:
    return rx.tabs.trigger(label, *extra, value=value, class_name="hub-tab")


def _views() -> rx.Component:
    state = ContractDetailState
    return rx.tabs.root(
        rx.tabs.list(
            _tab("Source", "source"),
            _tab("Changes", "changes"),
            _tab("Lint", "lint"),
            _tab("Versions", "versions"),
            _tab("Related", "related"),
        ),
        rx.tabs.content(_source_viewer(), value="source"),
        rx.tabs.content(_diff_viewer(), value="changes"),
        rx.tabs.content(_lint_results_panel(), value="lint"),
        rx.tabs.content(_version_history(), value="versions"),
        rx.tabs.content(_related_contracts(), value="related"),
        value=state.view,
        on_change=state.show_view,
        min_width="0",
    )


def _source_viewer() -> rx.Component:
    return contract_source_viewer(
        source_code=ContractDetailState.selected_version_source_code,
        source_download_url=ContractDetailState.source_download_url,
        source_download_filename=ContractDetailState.source_download_filename,
        version_label=ContractDetailState.version_label,
        line_count_label=ContractDetailState.source_line_count_label,
        has_source_code=ContractDetailState.has_source_code,
        custom_attrs={"data-testid": "contract-source-viewer"},
    )


def _diff_viewer() -> rx.Component:
    return contract_version_diff_viewer(
        selected_version=ContractDetailState.version_label,
        previous_version=ContractDetailState.selected_version_diff_previous_version,
        has_previous_version=ContractDetailState.selected_version_diff_has_previous_version,
        has_diff_content=ContractDetailState.has_selected_version_diff_content,
        added_lines_label=ContractDetailState.selected_version_diff_added_lines_label,
        removed_lines_label=ContractDetailState.selected_version_diff_removed_lines_label,
        unified_diff=ContractDetailState.selected_version_diff_unified_text,
        custom_attrs={"data-testid": "contract-version-diff-viewer"},
    )


def _lint_results_panel() -> rx.Component:
    return contract_lint_results_panel(
        has_lint_report=ContractDetailState.selected_version_has_lint_report,
        lint_status_label=ContractDetailState.selected_version_lint_status_label,
        lint_status_color_scheme=ContractDetailState.selected_version_lint_status_color_scheme,
        lint_summary_copy=ContractDetailState.selected_version_lint_summary_copy,
        error_count_label=ContractDetailState.selected_version_lint_error_count_label,
        warning_count_label=ContractDetailState.selected_version_lint_warning_count_label,
        info_count_label=ContractDetailState.selected_version_lint_info_count_label,
        findings=ContractDetailState.selected_version_lint_findings,
        has_findings=ContractDetailState.has_selected_version_lint_findings,
        custom_attrs={"data-testid": "contract-lint-results-panel"},
    )


def _version_history() -> rx.Component:
    return contract_version_history(
        versions=ContractDetailState.available_versions,
        selected_version=ContractDetailState.version_label,
        selected_version_published_label=ContractDetailState.published_label,
        selected_version_changelog=ContractDetailState.selected_version_changelog,
        has_selected_version_changelog=ContractDetailState.has_selected_version_changelog,
        selected_version_is_latest_public=ContractDetailState.selected_version_is_latest_public,
        custom_attrs={"data-testid": "contract-version-history"},
    )


def _related_contracts() -> rx.Component:
    return contract_related_contracts(
        outgoing_relations=ContractDetailState.outgoing_related_contracts,
        incoming_relations=ContractDetailState.incoming_related_contracts,
        has_outgoing_relations=ContractDetailState.has_outgoing_related_contracts,
        has_incoming_relations=ContractDetailState.has_incoming_related_contracts,
        custom_attrs={"data-testid": "contract-related-contracts"},
    )


def _playground_action() -> rx.Component:
    return rx.fragment(
        rx.cond(
            ContractDetailState.playground_href != "",
            link_button(
                "Open in Playground",
                ContractDetailState.playground_href,
                icon="play",
                primary=True,
                external=True,
                custom_attrs={"data-testid": "contract-playground-link"},
            ),
        ),
        rx.cond(
            ContractDetailState.playground_error != "",
            rx.el.p(ContractDetailState.playground_error, class_name="hub-field-error"),
        ),
    )


def _star_button() -> rx.Component:
    return rx.el.button(
        rx.icon("star", size=17),
        rx.cond(ContractDetailState.starred_by_current_user, "Starred", "Star contract"),
        id="contract-star-toggle",
        type="button",
        class_name="hub-button",
        on_click=ContractDetailState.toggle_star,
        disabled=ContractDetailState.star_pending,
        custom_attrs={
            "aria-pressed": ContractDetailState.starred_by_current_user,
            "data-testid": "contract-star-toggle",
        },
    )


def _rating_button(score: int) -> rx.Component:
    chosen = ContractDetailState.current_user_rating_score.to(int)
    return rx.el.button(
        rx.icon("star", size=22),
        type="button",
        class_name=rx.cond(chosen >= score, "on", ""),
        on_click=ContractDetailState.submit_rating(score),
        disabled=ContractDetailState.rating_pending,
        custom_attrs={
            "aria-label": f"Rate {score} out of 5",
            "aria-pressed": chosen == score,
            "data-testid": f"contract-rating-option-{score}",
        },
    )


def _rating() -> rx.Component:
    return rx.el.div(
        rx.el.fieldset(
            rx.el.legend("Rate this contract", class_name="hub-visually-hidden"),
            *[_rating_button(score) for score in range(1, 6)],
            class_name="hub-rating",
        ),
        rx.el.p(
            ContractDetailState.current_user_rating_label,
            class_name="hub-small hub-muted",
            text_align="center",
            custom_attrs={"aria-live": "polite"},
        ),
    )


def _login_prompt() -> rx.Component:
    return rx.fragment(
        rx.el.p(ContractDetailState.engagement_login_copy, class_name="hub-small hub-muted"),
        rx.el.button(
            "Log in to star and rate",
            type="button",
            class_name="hub-button",
            on_click=ContractDetailState.begin_engagement_login,
            custom_attrs={"data-testid": "contract-engagement-login"},
        ),
    )


def _engagement_panel() -> rx.Component:
    state = ContractDetailState
    return rx.el.section(
        rx.cond(state.is_authenticated, rx.fragment(_star_button(), _rating()), _login_prompt()),
        message_banner(
            state.engagement_success_message,
            tone="success",
            test_id="contract-engagement-success",
        ),
        message_banner(
            state.engagement_error_message, tone="error", test_id="contract-engagement-error"
        ),
        class_name="hub-panel hub-stack",
        style={"--hub-gap": ".7rem"},
        custom_attrs={"aria-label": "Star and rate", "data-testid": "contract-engagement-panel"},
    )


def _labels(labels: rx.Var[list[str]]) -> rx.Component:
    return rx.el.span(
        rx.foreach(labels, contract_metadata_badge),
        class_name="hub-row",
        style={"gap": ".3rem", "justifyContent": "flex-end"},
    )


def _fact_link(label: str, href: rx.Var[str]) -> rx.Component:
    return rx.link(label, href=href, is_external=True, class_name="hub-text-link")


def _facts_panel() -> rx.Component:
    state = ContractDetailState
    return rx.el.div(
        facts(
            rx.cond(
                state.package_href != "",
                fact(
                    "Package",
                    rx.link("View release", href=state.package_href, class_name="hub-text-link"),
                ),
            ),
            fact("Updated", state.updated_label),
            rx.cond(state.has_license, fact("License", state.license_label)),
            rx.cond(state.has_network, fact("Network", state.network_label)),
            rx.cond(
                state.category_labels.length() > 0, fact("Category", _labels(state.category_labels))
            ),
            rx.cond(state.has_tags, fact("Tags", _labels(state.tag_labels))),
            rx.cond(
                state.has_documentation_url,
                fact("Docs", _fact_link("Read documentation", state.documentation_url)),
            ),
            rx.cond(
                state.has_source_repository_url,
                fact("Repository", _fact_link("Open repository", state.source_repository_url)),
            ),
        ),
        class_name="hub-panel",
        style={"paddingBlock": ".6rem"},
    )


def _author_name() -> rx.Component:
    state = ContractDetailState
    return rx.cond(
        state.has_author_profile_href,
        rx.link(state.author_name, href=state.author_profile_href, class_name="hub-text-link"),
        rx.el.b(state.author_name),
    )


def _author_panel() -> rx.Component:
    state = ContractDetailState
    return rx.el.section(
        rx.el.div(
            avatar(state.author_initials, size="2.6rem"),
            rx.el.div(
                rx.el.div(_author_name()),
                rx.el.span(state.author_secondary, class_name="hub-small hub-muted"),
            ),
            class_name="hub-person",
        ),
        rx.cond(state.has_author_bio, rx.el.p(state.author_bio, class_name="hub-small hub-muted")),
        rx.cond(
            state.has_author_links,
            rx.el.div(
                rx.foreach(
                    state.author_links, lambda link: _fact_link(link["label"], link["href"])
                ),
                class_name="hub-row hub-small",
            ),
        ),
        class_name="hub-panel hub-stack",
        style={"--hub-gap": ".8rem"},
        custom_attrs={"aria-label": "Author"},
    )


def _contract() -> rx.Component:
    return rx.el.div(
        _header(),
        rx.el.div(
            _views(),
            rx.el.aside(
                _playground_action(),
                _engagement_panel(),
                _facts_panel(),
                _author_panel(),
                class_name="hub-side",
                custom_attrs={"aria-label": "Contract actions and facts"},
            ),
            class_name="hub-detail",
        ),
        class_name="hub-stack",
    )


def _missing_state() -> rx.Component:
    return rx.box(
        empty_state(
            "Contract not found",
            "It may be unpublished, or the address may be wrong.",
            link_button("Browse contracts", BROWSE_ROUTE, primary=True),
        ),
        custom_attrs={"data-testid": "contract-detail-missing"},
    )


def index() -> rx.Component:
    """Render the public contract page."""
    return app_shell(
        rx.box(
            rx.cond(
                ContractDetailState.is_ready,
                _contract(),
                rx.cond(
                    ContractDetailState.is_missing,
                    _missing_state(),
                    page_loading_state(
                        title="Loading contract",
                        body="Reading its source and versions.",
                        test_id="contract-detail-loading",
                    ),
                ),
            ),
            custom_attrs={"data-testid": "contract-detail-page"},
        ),
        section="contracts",
    )


__all__ = ["ON_LOAD", "ROUTE", "index"]
