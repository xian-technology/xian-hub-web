"""Which address the page state on the server was loaded for."""

from __future__ import annotations

import reflex as rx


class NavigationState(rx.State):
    """Page state outlives a visit, so a page has to know whose content it holds."""

    loaded_address: str = ""

    def finish_loading(self) -> None:
        """Run after a page's own load handlers."""
        url = self.router.url
        self.loaded_address = f"{url.path.rstrip('/')}?{url.query}"


__all__ = ["NavigationState"]
