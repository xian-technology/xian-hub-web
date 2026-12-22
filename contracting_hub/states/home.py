"""Contract shelves for the homepage, read again on every visit."""

from __future__ import annotations

from collections.abc import Callable
from typing import TypedDict

import reflex as rx

from contracting_hub.services.homepage import (
    HomePageContractSummary,
    HomePageSnapshot,
    load_public_home_page_snapshot_safe,
)
from contracting_hub.utils import build_contract_rating_display, format_contract_calendar_date
from contracting_hub.utils.meta import build_contract_detail_path


class ShelfRow(TypedDict):
    name: str
    contract: str
    href: str
    note: str


class Shelf(TypedDict):
    title: str
    rows: list[ShelfRow]


def _version_note(summary: HomePageContractSummary) -> str:
    return f"v{summary.semantic_version}" if summary.semantic_version else ""


def _engagement_note(summary: HomePageContractSummary) -> str:
    if summary.star_count:
        return "1 star" if summary.star_count == 1 else f"{summary.star_count} stars"
    return build_contract_rating_display(
        average_rating=summary.average_rating, rating_count=summary.rating_count
    ).headline


def _update_note(summary: HomePageContractSummary) -> str:
    return format_contract_calendar_date(summary.updated_at)


def _shelf(
    title: str,
    summaries: tuple[HomePageContractSummary, ...],
    note: Callable[[HomePageContractSummary], str],
) -> Shelf:
    rows = [
        ShelfRow(
            name=summary.display_name,
            contract=summary.contract_name,
            href=build_contract_detail_path(summary.slug),
            note=note(summary),
        )
        for summary in summaries
    ]
    return Shelf(title=title, rows=rows)


def build_home_shelves(snapshot: HomePageSnapshot) -> list[Shelf]:
    """Return the shelves worth showing. Popularity needs at least one star or rating."""
    engaged = tuple(s for s in snapshot.trending_contracts if s.star_count or s.rating_count)
    shelves = [
        _shelf("Featured", snapshot.featured_contracts, _version_note),
        _shelf("Popular", engaged, _engagement_note),
        _shelf("Recently updated", snapshot.recently_updated_contracts, _update_note),
    ]
    return [shelf for shelf in shelves if shelf["rows"]]


class HomeState(rx.State):
    shelves: list[Shelf] = []

    def load_shelves(self) -> None:
        self.shelves = build_home_shelves(load_public_home_page_snapshot_safe())


__all__ = ["HomeState", "Shelf", "ShelfRow", "build_home_shelves"]
