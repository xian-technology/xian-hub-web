from __future__ import annotations

from urllib.parse import parse_qs, urlparse

import pytest
from playwright.sync_api import Page, expect

pytestmark = [pytest.mark.playwright, pytest.mark.timeout(120)]


def test_anonymous_users_can_browse_search_and_filter_contracts(
    page: Page,
    live_server_url: str,
) -> None:
    page.goto(f"{live_server_url}/browse")

    browse_results = page.locator('[data-testid="browse-results"]')
    browse_cards = page.locator('[data-testid="browse-result-card"]')

    expect(browse_results).to_be_visible()
    expect(browse_cards).to_have_count(3)
    expect(page.get_by_text("Draft Escrow")).to_have_count(0)

    filters = page.locator('[data-testid="browse-filters"]')
    filters.locator('input[name="query"]').fill(" escrow ")
    filters.locator('select[name="category"]').select_option("tooling")
    filters.locator('select[name="tag"]').select_option("utilities")
    filters.locator('select[name="sort"]').select_option("alphabetical")
    filters.get_by_role("button", name="Search").click()

    expect(browse_cards).to_have_count(1)
    expect(browse_cards.first).to_contain_text("Escrow Toolkit")
    expect(browse_results).to_contain_text("Showing 1-1 of 1")

    query = parse_qs(urlparse(page.url).query)
    assert query == {
        "query": ["escrow"],
        "category": ["tooling"],
        "tag": ["utilities"],
        "sort": ["alphabetical"],
    }

    filters.get_by_role("button", name="Clear").click()
    expect(page).to_have_url(f"{live_server_url}/browse")
    expect(browse_cards).to_have_count(3)
    expect(filters.locator('select[name="sort"]')).to_have_value("featured")


def test_browse_filter_can_be_submitted_before_a_server_round_trip(
    page: Page, live_server_url: str
) -> None:
    page.goto(f"{live_server_url}/browse")
    expect(page.locator('[data-testid="browse-result-card"]')).to_have_count(3)

    form = page.locator('[data-testid="browse-filters"] form')
    form.evaluate("""form => {
        const sort = form.elements.namedItem('sort');
        sort.value = 'alphabetical';
        sort.dispatchEvent(new Event('change', { bubbles: true }));
    }""")

    expect(page).to_have_url(f"{live_server_url}/browse?sort=alphabetical")
    expect(form.locator('select[name="sort"]')).to_have_value("alphabetical")
    page.go_back()
    expect(form.locator('select[name="sort"]')).to_have_value("featured")
    page.go_forward()
    expect(form.locator('select[name="sort"]')).to_have_value("alphabetical")


def test_clear_restores_unsubmitted_browse_filters(page: Page, live_server_url: str) -> None:
    page.goto(f"{live_server_url}/browse")
    expect(page.locator('[data-testid="browse-result-card"]')).to_have_count(3)

    filters = page.locator('[data-testid="browse-filters"]')
    query = filters.locator('input[name="query"]')
    sort = filters.locator('select[name="sort"]')
    query.fill("draft search")
    sort.select_option("alphabetical")
    filters.get_by_role("button", name="Clear").click()

    expect(page).to_have_url(f"{live_server_url}/browse")
    expect(query).to_have_value("")
    expect(sort).to_have_value("featured")


def test_anonymous_users_can_open_contract_detail_switch_versions_and_view_diffs(
    page: Page,
    live_server_url: str,
) -> None:
    response = page.goto(f"{live_server_url}/contracts/escrow")
    assert response is not None and response.status == 200

    detail_header = page.locator('[data-testid="contract-detail-header"]')
    version_history = page.locator('[data-testid="contract-version-history"]')
    diff_viewer = page.locator('[data-testid="contract-version-diff-viewer"]')
    source_viewer = page.locator('[data-testid="contract-source-viewer"]')

    expect(detail_header).to_be_visible()
    expect(detail_header).to_contain_text("Escrow")
    expect(detail_header).to_contain_text("con_escrow")
    expect(source_viewer).to_contain_text("released escrow")

    page.get_by_role("tab", name="Changes").click()
    expect(diff_viewer).to_be_visible()
    expect(diff_viewer).to_contain_text("2.0.0")
    expect(diff_viewer).to_contain_text("1.0.0")
    expect(diff_viewer).to_contain_text("released escrow")
    expect(diff_viewer).to_contain_text("legacy escrow")
    expect(diff_viewer).not_to_contain_text("draft escrow")

    page.get_by_role("tab", name="Versions").click()
    expect(version_history).to_contain_text("2.0.0")
    version_history.locator("a").filter(has_text="1.0.0").click()

    expect(page).to_have_url(f"{live_server_url}/contracts/escrow?version=1.0.0")
    expect(version_history).to_contain_text("Release notes for 1.0.0")
    page.get_by_role("tab", name="Source").click()
    expect(source_viewer).to_contain_text("legacy escrow")
    page.get_by_role("tab", name="Changes").click()
    expect(diff_viewer).to_contain_text("First public release")


def test_package_search_and_pinned_navigation(page: Page, live_server_url: str):
    page.goto(live_server_url)
    catalog = page.get_by_test_id("package-catalog")
    expect(catalog.get_by_role("heading", name="Payments")).to_be_visible()
    catalog.get_by_label("Search packages").fill("con_escrow")
    catalog.get_by_role("radio", name="Product").check(force=True)
    catalog.get_by_role("button", name="Search").click()
    expect(page).to_have_url(f"{live_server_url}/?kind=product&query=con_escrow")
    catalog.get_by_role("heading", name="Payments").click()
    expect(page).to_have_url(f"{live_server_url}/packages/payments?version=3.0.0")
    page.reload()
    page.get_by_text("con_escrow", exact=True).click()
    expect(page).to_have_url(f"{live_server_url}/contracts/escrow?version=2.0.0")
    page.get_by_role("link", name="View release").click()
    expect(page.get_by_text("con_escrow", exact=True)).to_be_visible()
    page.goto(f"{live_server_url}/packages/payments?version=9.9.9")
    expect(page.get_by_text("Package release not found")).to_be_visible()


def test_hub_api_shares_the_frontend_port(page: Page, live_server_url: str) -> None:
    base = f"{live_server_url}/api/v1"
    assert page.request.get(f"{base}/openapi.json").json()["servers"] == [{"url": "/api/v1"}]
    pin = f"{base}/packages/payments/releases/3.0.0"
    assert page.request.get(pin).json()["archive_available"] is False
    assert page.request.get(pin + "/archive").status == 404
    source = page.request.get(pin + "/contracts/con_escrow").json()
    assert source["version"] == "2.0.0"
    assert "settle_release_path" in source["source_code"]
