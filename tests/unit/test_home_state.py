from dataclasses import replace
from datetime import datetime, timezone

from contracting_hub.models import PublicationStatus
from contracting_hub.services.homepage import HomePageContractSummary, HomePageSnapshot
from contracting_hub.states.home import build_home_shelves

ESCROW = HomePageContractSummary(
    slug="escrow",
    contract_name="con_escrow",
    display_name="Escrow",
    short_summary="Hold funds until both sides confirm.",
    status=PublicationStatus.PUBLISHED,
    featured=False,
    semantic_version="1.1.0",
    author_name="Alice",
    primary_category_name="Payments",
    category_names=("Payments",),
    tag_names=(),
    updated_at=datetime(2026, 12, 3, tzinfo=timezone.utc),
    published_at=None,
    star_count=0,
    rating_count=0,
    average_rating=None,
)


def _snapshot(**shelves: tuple[HomePageContractSummary, ...]) -> HomePageSnapshot:
    empty = {
        "featured_contracts": (),
        "trending_contracts": (),
        "recently_updated_contracts": (),
    }
    return HomePageSnapshot(**{**empty, **shelves})


def test_home_leaves_out_shelves_with_nothing_to_show() -> None:
    assert build_home_shelves(_snapshot()) == []


def test_home_calls_a_contract_popular_only_after_someone_starred_or_rated_it() -> None:
    rated = replace(ESCROW, rating_count=2, average_rating=4.5)
    starred = replace(ESCROW, star_count=1)

    assert build_home_shelves(_snapshot(trending_contracts=(ESCROW,))) == []
    shelf = build_home_shelves(_snapshot(trending_contracts=(starred, rated, ESCROW)))[0]

    assert shelf["title"] == "Popular"
    assert [row["note"] for row in shelf["rows"]] == ["1 star", "4.5 avg"]


def test_home_rows_link_to_the_contract_and_name_what_changed() -> None:
    shelves = build_home_shelves(
        _snapshot(featured_contracts=(ESCROW,), recently_updated_contracts=(ESCROW,))
    )

    assert [shelf["title"] for shelf in shelves] == ["Featured", "Recently updated"]
    assert shelves[0]["rows"][0] == {
        "name": "Escrow",
        "contract": "con_escrow",
        "href": "/contracts/escrow",
        "note": "v1.1.0",
    }
    assert shelves[1]["rows"][0]["note"] == "Dec 3, 2026"
