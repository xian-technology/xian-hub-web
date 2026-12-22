"""Package catalog and immutable release pages."""

import reflex as rx

from contracting_hub.components import app_shell, page_error_state, page_loading_state
from contracting_hub.components.primitives import (
    SUBMIT_ON_CHANGE,
    breadcrumbs,
    copy_event,
    digest,
    empty_state,
    fact,
    facts,
    link_button,
)
from contracting_hub.models import ContractPackageKind
from contracting_hub.states import AuthState
from contracting_hub.states.packages import PackageState as State
from contracting_hub.utils.meta import BROWSE_ROUTE, HOME_ROUTE

ROUTE = "/packages/[slug]"
ON_LOAD = [AuthState.sync_auth_state, State.load_release]
SEARCH_FORM_ID = "package-search"
VALIDATE_COMMAND = "xian contract bundle validate contract-bundle.json"


def _card(card):
    return rx.link(
        rx.el.div(
            rx.el.span(card["kind"], class_name="hub-chip"),
            rx.el.span(card["version"], class_name="hub-mono hub-muted"),
            class_name="hub-row hub-spread",
        ),
        rx.el.h3(card["title"]),
        rx.el.p(card["summary"]),
        rx.el.div(
            rx.foreach(
                card["contracts"].to(list[str])[:3],
                lambda name: rx.el.span(name, class_name="hub-chip mono outline"),
            ),
            rx.cond(
                card["contracts"].to(list[str]).length() > 3,
                rx.el.span(
                    "+", card["contracts"].to(list[str]).length() - 3, class_name="hub-chip mono"
                ),
            ),
            class_name="hub-row",
            style={"gap": ".35rem"},
        ),
        href=card["href"],
        class_name="hub-card",
    )


def catalog_search():
    """Search packages. The type choices below the hero belong to this same form."""
    return rx.form(
        rx.el.div(
            rx.icon("search", size=19),
            rx.el.input(
                name="query",
                type="search",
                placeholder="Try “dex” or “con_pairs”",
                default_value=State.query,
                custom_attrs={"aria-label": "Search packages"},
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
        id=SEARCH_FORM_ID,
        key=State.query + "|" + State.kind,
        on_submit=State.search,
        width="100%",
        max_width="40rem",
    )


def _kind_choice(label: str, value: str):
    return rx.el.label(
        rx.el.input(
            type="radio",
            name="kind",
            value=value,
            form=SEARCH_FORM_ID,
            default_checked=State.kind == value,
            custom_attrs=SUBMIT_ON_CHANGE,
        ),
        label,
    )


def _kind_filter():
    return rx.el.fieldset(
        rx.el.legend("Package type", class_name="hub-visually-hidden"),
        _kind_choice("All", ""),
        *[_kind_choice(kind.value.title(), kind.value) for kind in ContractPackageKind],
        key=State.kind,
        class_name="hub-segments",
    )


def _no_packages():
    return rx.cond(
        State.is_filtered,
        empty_state(
            "No matching packages",
            "Check the spelling, or search by a contract name such as con_pairs.",
            link_button("Show all packages", HOME_ROUTE),
        ),
        empty_state(
            "No packages published yet",
            "Individual contracts may already be available.",
            link_button("Browse contracts", BROWSE_ROUTE),
        ),
    )


def catalog_results():
    return rx.el.section(
        rx.el.div(
            rx.el.div(
                rx.el.h2(rx.cond(State.is_filtered, "Results", "Packages"), class_name="hub-title"),
                rx.cond(
                    State.is_filtered,
                    rx.link("Clear search", href=HOME_ROUTE, class_name="hub-text-link hub-small"),
                ),
                class_name="hub-row",
            ),
            _kind_filter(),
            class_name="hub-toolbar",
        ),
        rx.cond(
            State.error != "",
            page_error_state(
                title="Packages could not be loaded",
                body="Reload the page to try again.",
                test_id="package-catalog-error",
            ),
            rx.cond(
                State.loading,
                page_loading_state(
                    title="Loading packages",
                    body="Reading the latest releases.",
                    test_id="package-catalog-loading",
                ),
                rx.cond(
                    State.cards.length() > 0,
                    rx.el.div(rx.foreach(State.cards, _card), class_name="hub-cards hub-rise"),
                    _no_packages(),
                ),
            ),
        ),
        class_name="hub-stack",
        style={"--hub-gap": "1.25rem"},
    )


def _step(item, index):
    """Render one deployment step; the whole card opens the contract's source."""
    return rx.el.li(
        rx.el.div(
            rx.el.div(
                rx.link(item["name"], href=item["href"], class_name="hub-item-link hub-mono"),
                rx.cond(item["optional"], rx.el.span("Optional", class_name="hub-chip outline")),
                rx.icon("arrow-right", size=17, class_name="hub-muted", margin_left="auto"),
                class_name="hub-row",
            ),
            rx.el.div(
                rx.el.span(item["role"]),
                rx.cond(item["chi"] != "", rx.el.span(item["chi"], " chi")),
                digest(item["digest"], name="source hash"),
                class_name="hub-meta",
            ),
            rx.cond(
                item["requirements"] != "",
                rx.el.div(
                    rx.icon("plug", size=15),
                    rx.el.span("Needs ", item["requirements"]),
                    class_name="hub-row hub-small",
                    style={"gap": ".45rem"},
                ),
            ),
            class_name="hub-panel",
        ),
        class_name=rx.cond(item["optional"], "optional", ""),
        style={"--i": index},
    )


def _version(version):
    return rx.link(
        version["label"],
        href=version["href"],
        class_name="hub-chip mono outline",
        custom_attrs={"aria-current": rx.cond(version["selected"], "page", "false")},
    )


def _release_header(release):
    return rx.el.header(
        breadcrumbs(rx.link("Packages", href=HOME_ROUTE), release["title"]),
        rx.el.div(
            rx.el.h1(release["title"], class_name="hub-page-title"),
            rx.el.span(release["kind"], class_name="hub-chip"),
            class_name="hub-row",
        ),
        rx.el.p(release["summary"], class_name="hub-lead"),
        class_name="hub-stack",
        style={"--hub-gap": ".9rem"},
    )


def _deployment_plan(release):
    return rx.el.section(
        rx.el.div(
            rx.el.h2("Deployment order", class_name="hub-title"),
            rx.el.p(
                "Deploy these contracts from top to bottom. Open one to read its source.",
                class_name="hub-muted",
            ),
        ),
        rx.el.ol(rx.foreach(release["items"], _step), class_name="hub-plan"),
        class_name="hub-stack",
        style={"--hub-gap": ".6rem"},
    )


def _release_actions(release):
    return rx.fragment(
        rx.cond(
            release["downloadable"],
            rx.el.button(
                rx.icon("download", size=17),
                "Download package",
                type="button",
                class_name="hub-button primary",
                on_click=State.download_release,
            ),
            rx.el.p(
                "The original manifest is unavailable. Open a contract to download its source.",
                class_name="hub-small hub-muted",
            ),
        ),
        rx.cond(
            release["documentation"] != "",
            link_button("Documentation", release["documentation"], icon="book-open", external=True),
        ),
        rx.cond(
            release["repository"] != "",
            link_button(
                "Owner repository", release["repository"], icon="git-branch", external=True
            ),
        ),
    )


def _release_facts(release):
    return rx.el.div(
        facts(
            fact(
                "Releases",
                rx.el.span(
                    rx.foreach(release["versions"], _version),
                    class_name="hub-row",
                    style={"gap": ".35rem", "justifyContent": "flex-end"},
                ),
            ),
            fact("Contains", release["count"]),
            rx.cond(
                release["commit"] != "",
                fact("Source commit", digest(release["commit"], name="source commit")),
            ),
            rx.cond(
                release["manifest_hash"] != "",
                fact("Manifest hash", digest(release["manifest_hash"], name="manifest hash")),
            ),
        ),
        class_name="hub-panel",
        style={"paddingBlock": ".6rem"},
    )


def _validation_steps():
    return rx.el.section(
        rx.el.h2("Check your download", class_name="hub-subtitle"),
        rx.el.ol(
            rx.el.li("Install the Xian CLI and extract the ZIP."),
            rx.el.li(
                "Run this in the extracted folder:",
                rx.el.div(
                    rx.el.code(VALIDATE_COMMAND),
                    rx.el.button(
                        rx.icon("copy", size=15),
                        type="button",
                        class_name="hub-icon-button",
                        on_click=copy_event(VALIDATE_COMMAND, "Command copied"),
                        custom_attrs={"aria-label": "Copy command"},
                    ),
                    class_name="hub-command",
                ),
            ),
            rx.el.li("Follow the owner's setup guide for constructor arguments and services."),
            class_name="hub-steps",
        ),
        rx.el.p("Validation never deploys anything.", class_name="hub-small hub-muted"),
        class_name="hub-panel hub-stack",
        style={"--hub-gap": ".8rem"},
    )


def _release(release):
    return rx.el.div(
        _release_header(release),
        rx.el.div(
            _deployment_plan(release),
            rx.el.aside(
                _release_actions(release),
                _release_facts(release),
                rx.cond(release["downloadable"], _validation_steps()),
                class_name="hub-side",
                custom_attrs={"aria-label": "Release actions and facts"},
            ),
            class_name="hub-detail",
        ),
        class_name="hub-stack",
    )


def index():
    return app_shell(
        rx.cond(
            State.error != "",
            page_error_state(
                title="This release could not be loaded",
                body="Reload the page to try again.",
                test_id="package-release-error",
            ),
            rx.cond(
                State.loading,
                page_loading_state(
                    title="Loading release",
                    body="Reading its contracts and hashes.",
                    test_id="package-release-loading",
                ),
                rx.cond(
                    State.release,
                    _release(State.release),
                    empty_state(
                        "Package release not found",
                        "It may have been withdrawn, or the version in the address is wrong.",
                        link_button("Show all packages", HOME_ROUTE),
                    ),
                ),
            ),
        ),
        section="packages",
    )
