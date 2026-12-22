from datetime import datetime, timezone

from contracting_hub.services.contract_browse import (
    ContractBrowseFilterOption,
    ContractBrowseSnapshot,
    ContractBrowseSort,
    ContractBrowseSummary,
)
from contracting_hub.states import browse
from contracting_hub.states.browse import BrowseState

ESCROW = ContractBrowseSummary(
    slug="escrow",
    contract_name="con_escrow",
    display_name="Escrow",
    short_summary="Hold funds until both sides confirm.",
    featured=True,
    semantic_version="1.1.0",
    author_name="Alice",
    primary_category_name="Payments",
    category_names=("Payments",),
    tag_names=("escrow",),
    updated_at=datetime(2026, 2, 5, tzinfo=timezone.utc),
    published_at=None,
    star_count=4,
    rating_count=3,
    average_rating=4.7,
)


def _open(monkeypatch, **values: object) -> BrowseState:
    snapshot = ContractBrowseSnapshot(
        **{
            "results": (ESCROW,),
            "available_categories": (ContractBrowseFilterOption("payments", "Payments", 7),),
            "available_tags": (ContractBrowseFilterOption("escrow", "Escrow tag", 2),),
            "query": "",
            "category_slug": None,
            "tag": None,
            "sort": ContractBrowseSort.FEATURED,
            "current_page": 1,
            "page_size": 1,
            "total_results": 1,
            "total_pages": 1,
            **values,
        }
    )
    monkeypatch.setattr(browse, "load_public_contract_browse_snapshot_safe", lambda **_: snapshot)
    state = BrowseState(_reflex_internal_init=True)
    state.load_page()
    return state


def test_a_middle_result_page_keeps_the_filters_in_every_link(monkeypatch) -> None:
    state = _open(
        monkeypatch,
        query="hold",
        category_slug="payments",
        tag="escrow",
        sort=ContractBrowseSort.ALPHABETICAL,
        current_page=2,
        total_results=3,
        total_pages=3,
    )
    base = "/browse?query=hold&category=payments&tag=escrow&sort=alphabetical"

    assert state.result_window_label == "Showing 2-2 of 3"
    assert state.previous_page_href == base
    assert state.next_page_href == f"{base}&page=3"
    assert [(link["label"], link["is_current"]) for link in state.pagination_links] == [
        ("1", False),
        ("2", True),
        ("3", False),
    ]
    assert [(item["label"], item["value"]) for item in state.active_filters] == [
        ("Search", "hold"),
        ("Category", "Payments"),
        ("Tag", "Escrow tag"),
    ]
    assert "Try a different search term" in state.empty_state_body


def test_an_unfiltered_catalog_offers_no_paging_and_no_filters(monkeypatch) -> None:
    state = _open(monkeypatch)

    assert state.has_results
    assert (state.previous_page_href, state.next_page_href) == ("", "")
    assert not state.has_active_filters
    assert "Publish more contracts" in state.empty_state_body
