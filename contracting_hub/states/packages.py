"""URL-driven discovery and download of complete package releases."""

from typing import Any
from urllib.parse import urlencode

import reflex as rx
from sqlalchemy.exc import SQLAlchemyError

from contracting_hub.database import session_scope
from contracting_hub.services.package_catalog import Card, Package, catalog, detail, download


class PackageState(rx.State):
    cards: list[Card] = []
    query: str = ""
    kind: str = ""
    release: Package | None = None
    error: str = ""
    loading: bool = True

    @rx.var
    def is_filtered(self) -> bool:
        return bool(self.query or self.kind)

    @rx.var
    def spotlight(self) -> Card | None:
        """The first release the unfiltered homepage opens up to show its contracts."""
        return self.cards[0] if self.cards and not self.is_filtered else None

    def load_catalog(self):
        params = self.router.url.query_parameters
        self.query = params.get("query", "")
        self.kind = params.get("kind", "")
        self.error = ""
        self.cards = []
        try:
            with session_scope() as session:
                self.cards = catalog(session, self.query, self.kind)
        except SQLAlchemyError:
            self.error = "Unable to load packages. Try again later."
        self.loading = False

    def search(self, form: dict[str, Any]):
        filters = {k: form[k].strip() for k in ("kind", "query") if form.get(k, "").strip()}
        return rx.redirect("/?" + urlencode(filters) if filters else "/")

    def _package_slug(self) -> str:
        return self.router.url.path.rstrip("/").rsplit("/", 1)[-1]

    def load_release(self):
        params = self.router.url.query_parameters
        self.error = ""
        self.release = None
        try:
            with session_scope() as session:
                self.release = detail(session, self._package_slug(), params.get("version"))
        except SQLAlchemyError:
            self.error = "Unable to load this release. Try again later."
        self.loading = False

    def download_release(self):
        if not self.release:
            return
        slug = self._package_slug()
        version = self.release["version"]
        with session_scope() as session:
            data = download(session, slug, version)
        if data is None:
            return rx.toast.error("Release unavailable. Reload the page and try again.")
        return rx.download(data=data, filename=f"{slug}-{version}.zip")
