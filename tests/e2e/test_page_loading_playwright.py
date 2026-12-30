from __future__ import annotations

import pytest
from playwright.sync_api import Page, expect

pytestmark = [pytest.mark.playwright, pytest.mark.timeout(120)]

# Notes every heading the page shows, frame by frame, with the address it appeared under.
RECORD_HEADINGS = """
window.seen = new Set();
(function note() {
  const heading = document.querySelector('main h1');
  if (heading) window.seen.add(location.pathname + ' ' + heading.innerText);
  requestAnimationFrame(note);
})();
"""


def _headings(page: Page) -> set[str]:
    # Playwright can see the new heading before the frame recorder does.
    page.evaluate("() => new Promise(requestAnimationFrame)")
    return set(page.evaluate("[...window.seen]"))


def test_a_page_never_shows_what_the_previous_address_loaded(
    page: Page, live_server_url: str
) -> None:
    page.add_init_script(RECORD_HEADINGS)
    heading = page.get_by_role("heading", level=1)

    page.goto(f"{live_server_url}/contracts/escrow")
    expect(heading).to_have_text("Escrow")
    page.goto(f"{live_server_url}/contracts/escrow-tools")
    expect(heading).to_have_text("Escrow Toolkit")
    assert _headings(page) == {"/contracts/escrow-tools Escrow Toolkit"}

    page.goto(f"{live_server_url}/browse?query=escrow")
    page.evaluate("window.seen.clear()")
    card = page.locator('[data-testid="browse-result-card"]').filter(has_text="con_escrow")
    card.get_by_role("link").first.click()
    expect(heading).to_have_text("Escrow")
    assert {seen for seen in _headings(page) if "/contracts/" in seen} == {
        "/contracts/escrow Escrow"
    }


@pytest.mark.parametrize(
    "path", ["/contracts/ESCROW", "/contracts/%C3%A4%20b", "/developers/ALICE/"]
)
def test_unusual_addresses_finish_loading(page: Page, live_server_url: str, path: str) -> None:
    page.goto(f"{live_server_url}{path}")

    expect(page.get_by_text("Loading contract")).to_have_count(0)
    expect(page.get_by_text("Loading developer profile")).to_have_count(0)
    expect(page.get_by_role("main").get_by_role("heading").first).to_be_visible()


def test_the_catalog_never_claims_to_be_empty_while_it_loads(
    page: Page, live_server_url: str
) -> None:
    page.goto(f"{live_server_url}/packages/payments")
    expect(page.get_by_role("heading", level=1)).to_have_text("Payments")
    page.evaluate(
        """() => new MutationObserver(() => {
          if (document.body.innerText.includes("No packages published")) window.claimedEmpty = true;
        }).observe(document.body, { childList: true, subtree: true })"""
    )
    page.get_by_role("navigation", name="Primary").get_by_role("link", name="Packages").click()
    expect(
        page.get_by_test_id("package-catalog").get_by_role("heading", name="Payments")
    ).to_be_visible()

    assert page.evaluate("window.claimedEmpty") is None


def test_a_search_never_shows_the_previous_results(page: Page, live_server_url: str) -> None:
    page.add_init_script(
        """
        window.cards = new Set();
        (function note() {
          document.querySelectorAll('[data-testid="browse-result-card"]')
            .forEach((card) => window.cards.add(card.innerText.includes("con_escrow_tools")));
          requestAnimationFrame(note);
        })();
        """
    )
    cards = page.locator('[data-testid="browse-result-card"]')
    page.goto(f"{live_server_url}/browse?query=con_escrow_tools")
    expect(cards.first).to_contain_text("con_escrow_tools")

    page.goto(f"{live_server_url}/browse?query=nothing%20f%C3%A4nds%20this")
    expect(page.get_by_text("No contracts found")).to_be_visible()

    assert page.evaluate("[...window.cards]") == []
