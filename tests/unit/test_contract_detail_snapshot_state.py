from dataclasses import replace
from datetime import datetime, timezone

from contracting_hub.models import ContractNetwork, LintStatus, PublicationStatus
from contracting_hub.services.contract_detail import (
    ContractDetailAuthorSummary,
    ContractDetailLintSummary,
    ContractDetailSnapshot,
    ContractDetailVersionSummary,
    build_empty_contract_detail_snapshot,
)
from contracting_hub.states import contract_detail
from contracting_hub.states.contract_detail import ContractDetailState

JAN = datetime(2026, 1, 5, tzinfo=timezone.utc)
FEB = datetime(2026, 2, 5, tzinfo=timezone.utc)
ESCROW = replace(
    build_empty_contract_detail_snapshot(slug="escrow"),
    found=True,
    display_name="Escrow",
    contract_name="con_escrow",
    contract_status=PublicationStatus.PUBLISHED,
    network=ContractNetwork.SANDBOX,
    author=ContractDetailAuthorSummary(
        display_name="Alice Validator",
        username="alice",
        bio="Builds escrows.",
        website_url="https://alice.example",
        github_url=None,
        xian_profile_url="https://xian.org/u/alice",
    ),
    selected_version="1.0.0",
    selected_version_status=PublicationStatus.DEPRECATED,
    selected_version_source_code="def seed():\n    pass\n",
    selected_version_lint=ContractDetailLintSummary(LintStatus.WARN, 1, 0, 1, 0, ()),
    available_versions=(
        ContractDetailVersionSummary("1.1.0", PublicationStatus.PUBLISHED, FEB, None, True),
        ContractDetailVersionSummary("1.0.0", PublicationStatus.DEPRECATED, JAN, None, False),
    ),
    star_count=3,
    rating_count=2,
    average_rating=4.5,
)


def _open(monkeypatch, snapshot: ContractDetailSnapshot) -> ContractDetailState:
    monkeypatch.setattr(
        contract_detail, "load_public_contract_detail_snapshot_safe", lambda **_: snapshot
    )
    state = ContractDetailState(_reflex_internal_init=True)
    state.load_page()
    return state


def test_an_opened_contract_shows_its_release_author_and_versions(monkeypatch) -> None:
    state = _open(monkeypatch, ESCROW)

    assert state.is_ready
    assert (state.display_name, state.version_label) == ("Escrow", "1.0.0")
    assert (state.version_status_label, state.contract_status_label) == ("Deprecated", "Published")
    assert state.selected_version_lint_status_label == "Warn"
    assert "Non-blocking" in state.selected_version_lint_summary_copy
    assert (state.author_name, state.author_secondary) == ("Alice Validator", "@alice")
    assert state.author_initials == "AV"
    assert state.author_profile_href == "/developers/alice"
    assert [link["label"] for link in state.author_links] == ["Website", "Xian"]
    assert [
        (version["semantic_version"], version["href"], version["is_selected"])
        for version in state.available_versions
    ] == [
        ("1.1.0", "/contracts/escrow", False),
        ("1.0.0", "/contracts/escrow?version=1.0.0", True),
    ]
    assert state.star_count == "3"


def test_a_contract_without_a_registered_author_names_the_curator(monkeypatch) -> None:
    author = build_empty_contract_detail_snapshot().author
    state = _open(monkeypatch, replace(ESCROW, author=author))

    assert (state.author_name, state.author_secondary) == ("Curated entry", "Curated author")
    assert (state.author_initials, state.author_profile_href) == ("CE", "")
    assert state.author_links == []


def test_an_unknown_contract_is_reported_missing(monkeypatch) -> None:
    state = _open(monkeypatch, build_empty_contract_detail_snapshot(slug="nope"))

    assert state.is_missing
    assert not state.is_ready
