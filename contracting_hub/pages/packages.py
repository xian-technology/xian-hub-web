"""Package catalog and immutable release pages."""

import reflex as rx

from contracting_hub.components import app_shell, page_section
from contracting_hub.models import ContractPackageKind
from contracting_hub.states import AuthState
from contracting_hub.states.packages import PackageState as State
from contracting_hub.theme import FILTER_SELECT_STYLE

ROUTE = "/packages/[slug]"
ON_LOAD = [AuthState.sync_auth_state, State.load_release]
MUTED = "var(--hub-color-text-muted)"
ACCENT = "var(--hub-color-accent-strong)"


def _card(card):
    return rx.link(
        page_section(
            rx.flex(
                rx.flex(
                    rx.badge(
                        card["kind"],
                        color_scheme=rx.cond(card["kind"] == "Product", "green", "bronze"),
                    ),
                    rx.text("v", card["version"], size="2", color=MUTED),
                    justify="between",
                    align="center",
                    width="100%",
                ),
                rx.heading(card["title"], size="5", letter_spacing="-0.03em"),
                rx.text(card["summary"], size="2", color=MUTED, line_height="1.6", flex="1"),
                rx.flex(
                    rx.hstack(
                        rx.icon("layers", size=16),
                        rx.text(card["count"], size="2", weight="medium"),
                        align="center",
                    ),
                    rx.icon("arrow-up-right", size=18),
                    justify="between",
                    align="center",
                    color=ACCENT,
                ),
                direction="column",
                gap="var(--hub-space-3)",
                height="100%",
            ),
            height="100%",
            transition="border-color 150ms ease",
            _hover={"border_color": "var(--hub-color-accent)"},
        ),
        href=card["href"],
        color="inherit",
        underline="none",
        min_width="0",
    )


def _filters():
    return rx.form(
        rx.grid(
            rx.input(
                rx.input.slot(rx.icon("search", size=16)),
                name="query",
                placeholder="Search packages or contract names",
                aria_label="Search packages",
                default_value=State.query,
                size="3",
                width="100%",
                min_width="0",
            ),
            rx.el.select(
                rx.el.option("All types", value=""),
                *[rx.el.option(k.value.title(), value=k.value) for k in ContractPackageKind],
                name="kind",
                default_value=State.kind,
                aria_label="Package type",
                style=FILTER_SELECT_STYLE,
            ),
            rx.button("Search", type="submit", size="3"),
            columns=rx.breakpoints(initial="1", sm="minmax(0, 1fr) 12rem auto"),
            align="center",
            gap="var(--hub-space-2)",
        ),
        key=State.query + "|" + State.kind,
        on_submit=State.search,
        width="100%",
    )


def catalog_section():
    return rx.vstack(
        rx.flex(
            rx.heading("Packages", size="6"),
            rx.cond(
                (State.query != "") | (State.kind != ""),
                rx.link("Clear filters", href="/"),
                rx.link("Browse individual contracts →", href="/browse"),
            ),
            justify="between",
            align="center",
            wrap="wrap",
            gap="var(--hub-space-3)",
            width="100%",
        ),
        _filters(),
        rx.cond(
            State.error != "",
            rx.text(State.error, role="alert"),
            rx.cond(
                State.loading,
                rx.spinner(),
                rx.cond(
                    State.cards.length() > 0,
                    rx.grid(
                        rx.foreach(State.cards, _card),
                        columns=rx.breakpoints(initial="1", sm="2", lg="3"),
                        gap="var(--hub-space-4)",
                        width="100%",
                    ),
                    page_section(
                        rx.cond(
                            (State.query != "") | (State.kind != ""),
                            rx.link("No matching packages. Show all packages", href="/"),
                            rx.text(
                                "No packages published yet. Browse individual contracts below."
                            ),
                        )
                    ),
                ),
            ),
        ),
        width="100%",
        gap="var(--hub-space-4)",
        align="stretch",
        custom_attrs={"data-testid": "package-catalog"},
    )


def _item(item):
    return rx.box(
        rx.flex(
            rx.flex(
                rx.code(item["order"], variant="soft", color_scheme="bronze"),
                rx.link(item["name"], href=item["href"], weight="bold", overflow_wrap="anywhere"),
                rx.text(item["role"], size="2", color=MUTED),
                align="center",
                gap="var(--hub-space-3)",
                wrap="wrap",
            ),
            rx.flex(
                rx.cond(item["chi"] != "", rx.text(item["chi"], " chi", size="2", color=MUTED)),
                rx.badge(item["deployment"], color_scheme="gray"),
                rx.link("View source →", href=item["href"], size="2"),
                align="center",
                wrap="wrap",
                gap="var(--hub-space-3)",
            ),
            justify="between",
            wrap="wrap",
            gap="var(--hub-space-3)",
        ),
        rx.cond(
            item["requirements"] != "",
            rx.text("Requires ", item["requirements"], size="2", margin_top="0.75rem"),
        ),
        rx.text(
            "SHA-256 · ",
            item["digest"],
            size="1",
            color=MUTED,
            overflow_wrap="anywhere",
            margin_top="0.6rem",
        ),
        padding_y="1rem",
        width="100%",
        border_top="1px solid var(--hub-color-line)",
    )


def _version(version):
    return rx.link(
        rx.badge(
            "v",
            version["label"],
            size="2",
            variant=rx.cond(State.release["version"] == version["label"], "solid", "soft"),
        ),
        href=version["href"],
    )


def _overview():
    release = State.release
    return page_section(
        rx.vstack(
            rx.hstack(
                rx.badge(release["kind"]),
                rx.text(release["count"], color=MUTED, size="2"),
                align="center",
            ),
            rx.heading(release["title"], size="8", letter_spacing="-0.04em"),
            rx.text(release["summary"], color=MUTED, max_width="48rem"),
            rx.flex(
                rx.text("Releases", weight="medium", size="2"),
                rx.foreach(release["versions"], _version),
                align="center",
                gap="var(--hub-space-2)",
                wrap="wrap",
            ),
            rx.flex(
                rx.cond(
                    release["downloadable"],
                    rx.button(
                        rx.icon("download", size=16),
                        "Download package",
                        on_click=State.download_release,
                    ),
                    rx.text(
                        "Original manifest unavailable. Download individual sources below.",
                        size="2",
                    ),
                ),
                rx.cond(
                    release["repository"] != "",
                    rx.link("Owner repository ↗", href=release["repository"], is_external=True),
                ),
                rx.cond(
                    release["documentation"] != "",
                    rx.link("Documentation ↗", href=release["documentation"], is_external=True),
                ),
                wrap="wrap",
                gap="var(--hub-space-4)",
                align="center",
            ),
            align="start",
            gap="var(--hub-space-4)",
            width="100%",
        ),
    )


def _installation():
    release = State.release
    return page_section(
        rx.vstack(
            rx.heading("Installation", size="5"),
            rx.text(
                "Extract the ZIP and run this command in the extracted directory."
                " Install the Xian CLI first."
            ),
            rx.code("xian contract bundle validate contract-bundle.json", overflow_wrap="anywhere"),
            rx.text(
                "The archive contains contract sources and the release manifest. "
                "Follow the owner's setup instructions for constructor arguments, services "
                "and application code. Validation does not deploy contracts.",
                size="2",
                color=MUTED,
            ),
            rx.cond(
                release["commit"] != "",
                rx.text("Source commit · ", release["commit"], size="2", overflow_wrap="anywhere"),
            ),
            rx.text(
                "Manifest SHA-256 · ", release["manifest_hash"], size="2", overflow_wrap="anywhere"
            ),
            align="start",
            gap="var(--hub-space-3)",
            width="100%",
        )
    )


def index():
    return app_shell(
        rx.link("← All packages", href="/"),
        rx.cond(
            State.error != "",
            rx.text(State.error, role="alert"),
            rx.cond(
                State.loading,
                rx.spinner(),
                rx.cond(
                    State.release,
                    rx.vstack(
                        _overview(),
                        page_section(
                            rx.heading("Contracts", size="5"),
                            rx.text(
                                "Listed in deployment order. Select a contract to inspect this "
                                "release or open it in the Playground.",
                                color=MUTED,
                                margin_y="1rem",
                            ),
                            rx.foreach(State.release["items"], _item),
                        ),
                        rx.cond(State.release["downloadable"], _installation()),
                        width="100%",
                        gap="var(--hub-space-5)",
                    ),
                    page_section(rx.heading("Package release not found", size="5")),
                ),
            ),
        ),
    )
