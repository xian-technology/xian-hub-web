"""Every visible text must be readable in both colour schemes (WCAG 2.1 AA)."""

from __future__ import annotations

import pytest
from playwright.sync_api import Browser, Page

pytestmark = [pytest.mark.playwright, pytest.mark.timeout(120)]

PUBLIC_PATHS = (
    "/",
    "/browse",
    "/contracts/escrow",
    "/packages/payments?version=3.0.0",
    "/developers",
    "/developers/alice",
    "/login",
    "/register",
)

# Paint every CSS colour onto a canvas to read it as sRGB, composite translucent layers
# up to the page background, then compare each text node with what lies behind it.
LOW_CONTRAST_TEXT = """() => {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 1;
  const context = canvas.getContext('2d', { willReadFrequently: true });
  const rgba = color => {
    context.clearRect(0, 0, 1, 1);
    context.fillStyle = color;
    context.fillRect(0, 0, 1, 1);
    const [r, g, b, a] = context.getImageData(0, 0, 1, 1).data;
    return [r, g, b, a / 255];
  };
  const over = (top, under) => top.slice(0, 3)
    .map((value, i) => value * top[3] + under[i] * (1 - top[3])).concat(1);
  const background = element => {
    const layers = [];
    for (let node = element; node; node = node.parentElement) {
      layers.push(rgba(getComputedStyle(node).backgroundColor));
      if (layers.at(-1)[3] === 1) break;
    }
    return layers.reverse().reduce((under, top) => over(top, under), [255, 255, 255, 1]);
  };
  const luminance = color => {
    const [r, g, b] = color.map(value => value / 255)
      .map(value => value <= .03928 ? value / 12.92 : ((value + .055) / 1.055) ** 2.4);
    return .2126 * r + .7152 * g + .0722 * b;
  };
  const found = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const text = walker.currentNode.textContent.trim();
    const element = walker.currentNode.parentElement;
    if (!text || !element.checkVisibility({ visibilityProperty: true })) continue;
    if (element.closest('script, style, option, :disabled, [aria-hidden=true]')) continue;
    const box = element.getBoundingClientRect();
    if (box.width <= 1 || box.height <= 1) continue;
    const style = getComputedStyle(element);
    const behind = background(element);
    const [hi, lo] = [luminance(over(rgba(style.color), behind)), luminance(behind)]
      .sort((a, b) => b - a);
    const size = parseFloat(style.fontSize);
    const large = size >= 24 || (size >= 18.66 && Number(style.fontWeight) >= 700);
    const ratio = (hi + .05) / (lo + .05);
    if (ratio < (large ? 3 : 4.5)) found.push(`${ratio.toFixed(2)} ${text.slice(0, 60)}`);
  }
  return found;
}"""


def low_contrast_text(page: Page, url: str) -> list[str]:
    page.goto(url)
    page.locator("#main-content").wait_for()
    page.wait_for_load_state("networkidle")
    return page.evaluate(LOW_CONTRAST_TEXT)


@pytest.mark.parametrize("color_scheme", ["light", "dark"])
def test_public_text_is_readable(browser: Browser, live_server_url: str, color_scheme: str) -> None:
    context = browser.new_context(color_scheme=color_scheme, reduced_motion="reduce")
    page = context.new_page()
    try:
        found = {path: low_contrast_text(page, live_server_url + path) for path in PUBLIC_PATHS}
    finally:
        context.close()
    assert {path: texts for path, texts in found.items() if texts} == {}
