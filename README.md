# xian-hub-web

[![CI](https://github.com/xian-technology/xian-hub-web/actions/workflows/validate.yml/badge.svg)](https://github.com/xian-technology/xian-hub-web/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

`xian-hub-web` is Xian Hub, the catalog of smart contracts for Xian. People search it by
product, purpose or contract name, read the source, compare versions and download a
verified package. Tools and AI agents use the same catalog through a read-only API.

The hub shows contracts; it does not own them. Every package comes from the repo that
maintains it and keeps that repo's hashes. The [user
guide](https://docs.xian.technology/tools/hub) explains how to find, check and deploy a
release.

## Overview

```mermaid
flowchart LR
  Developer["Visitor or admin"] --> UI["Reflex web UI"]
  UI --> Services["Domain services"]
  API["Read-only catalog API"] --> Services
  Services --> Repositories["Repositories"]
  Repositories --> SQLite["SQLite and FTS5"]
  Services --> Linter["xian-linter adapter"]
  UI --> Playground["Playground share link"]
  SQLite --> Search["Search and catalog views"]
```

- **Packages and releases.** A release shows its deployment order, roles, optional
  contracts, platform requirements and hashes. A ZIP combines the original manifest with
  its sources.
- **Contracts.** Search single sources, with highlighted code, version diffs, lint results,
  related contracts and ratings.
- **Playground.** Open the selected version in the
  [playground](https://github.com/xian-technology/xian-playground-web). The source travels
  in the link and is not deployed. No login is needed.
- **Developers.** Browse authors by their contracts, stars and ratings.
- **Admin workspace.** Create and edit contracts, publish versions, relate them to each
  other and choose featured content.

## Quick Start

You need Python 3.14 and [`uv`](https://docs.astral.sh/uv/).

```bash
uv sync --extra dev
cp .env.example .env
uv run alembic upgrade head       # create or migrate the database
uv run reflex run                 # http://localhost:3000
```

Fill the catalog from sibling checkouts. This publishes DEX, NFT, Stable Protocol,
Nameservice, Staking and XSC-0001 in one transaction, and updates their summaries when you
run it again:

```bash
uv run python -m contracting_hub.services.showcase ..
```

## Importing Packages

Import any `xian.contract_bundle.v1` manifest from a local checkout:

```bash
uv run python -m contracting_hub.services.contract_imports \
  ../xian-dex/contract-bundle.json

uv run python -m contracting_hub.services.contract_imports \
  ../xian-contracts/contracts/nameservice/contract-bundle.json \
  --package-kind standalone
```

The importer verifies the manifest and every source hash, then stores everything in one
transaction. It rejects a conflict instead of changing a published release.

Add a contract in the repo that owns it, then import it here:

- reusable standalone contracts belong in
  [`xian-contracts`](https://github.com/xian-technology/xian-contracts)
- contracts of a product belong in the product's repo, such as
  [`xian-dex`](https://github.com/xian-technology/xian-dex)
- network packaging belongs in
  [`xian-configs`](https://github.com/xian-technology/xian-configs)

A contract name has one owner, and the hub rejects a second one. Use manual entry in the
admin workspace only for drafts, emergencies and temporary reviews.
[docs/catalog-model.md](docs/catalog-model.md) explains packages, releases and ownership.

## Catalog API

The API runs in the same backend process and needs no node or wallet:

```bash
hub=http://127.0.0.1:8000
curl -fsSG "$hub/api/v1/packages" --data-urlencode 'query=con_pairs'
curl -fsS "$hub/api/v1/packages/xian-dex"
```

Open `/api/v1/docs` for interactive documentation. [docs/API.md](docs/API.md) lists every
route and says how to pin and verify a release.

## Configuration

| Variable | Meaning |
| --- | --- |
| `CONTRACTING_HUB_ENV` | `development` or `production` |
| `CONTRACTING_HUB_DB_PATH` | path of the SQLite file |
| `CONTRACTING_HUB_BOOTSTRAP_ADMIN_*` | optional credentials of a first admin |
| `CONTRACTING_HUB_PLAYGROUND_URL` | the playground to link to; default `http://127.0.0.1:3210`, where the sibling playground's `npm run serve` listens |

`.env.example` has the full list. A source that is too large for a playground link stays
available as a download. In Python, `load_settings(environ=...)` uses the given mapping
over the dotenv file; without it, it reads the process environment.

## Hosting

Run frontend and backend together, behind an HTTPS reverse proxy that forwards WebSockets:

```bash
uv run reflex run --env prod --single-port --frontend-port 8001 --backend-port 8001
```

Keep the SQLite database on persistent storage and back it up. A static export alone is
not a working site; [docs/HOSTING.md](docs/HOSTING.md) explains why, and covers routing,
storage and sign-in limits.

## Principles

- **The catalog only grows.** Contract versions are immutable snapshots. A new release
  adds rows and never rewrites history.
- **Presentation, not ownership.** Source, tests and bootstrap tools stay in the owner
  repos.
- **Search comes first.** SQLite FTS5 indexes names, descriptions, authors, tags and
  categories.
- **One set of rules.** Imports use the shared linter and the native IR validator for
  `xian_vm_v2`.
- **Own sign-in, no Reflex Enterprise.** Sessions use email, password and secure cookies,
  without an outside identity provider.
- **Layered code.** `pages/` and `states/` run the UI, `services/` hold the logic,
  `repositories/` the data access, and `integrations/` the outside tools.

## Key Directories

- `contracting_hub/` — the Reflex app; its [README](contracting_hub/README.md) describes
  each layer
  - `pages/`, `components/`, `states/` — the UI
  - `services/`, `repositories/`, `models/` — logic, data access and schema
  - `api.py`, `frontend_hosting.py` — catalog API and production routing
  - `integrations/`, `admin/`, `utils/` — adapters, admin workspace and helpers
- `migrations/` — Alembic migrations
- `assets/` — `hub.css` with the design tokens, self-hosted fonts and the favicon
- `tests/` — `unit/`, `integration/` and `e2e/` (Playwright)
- `docs/` — catalog model, API and hosting

## Validation

```bash
uv run ruff check .
uv run ruff format --check .
uv run pytest -x -q --timeout=30                 # full suite
uv run pytest -x -q --timeout=30 tests/unit
uv run pytest -x -q --timeout=30 tests/integration
uv run pytest --cov=contracting_hub --cov-report=term-missing --cov-fail-under=80
```

The browser tests need Chromium. Stop the dev server first, because both use `.web`:

```bash
uv run playwright install chromium
uv run pytest -x -q --timeout=30 tests/e2e
```

## Releases

`CHANGELOG.md` sets the next version and becomes the release notes. Pushing a
`vX.Y.Z` tag runs the release workflow. It checks that `pyproject.toml` matches
the tag, runs Ruff, the unit tests and a Reflex export, builds the Python distributions,
and creates the GitHub Release with them.

## Related Docs

- [AGENTS.md](AGENTS.md) — guidance for AI agents and contributors
- [docs/catalog-model.md](docs/catalog-model.md) — packages, releases, artifacts and ownership
- [docs/API.md](docs/API.md) — read-only catalog API
- [docs/HOSTING.md](docs/HOSTING.md) — production hosting and storage
- [Xian Hub on the docs site](https://docs.xian.technology/tools/hub) — user guide
- [`xian-linter`](https://github.com/xian-technology/xian-linter) — the linter behind the reports

## License

MIT, see [LICENSE](LICENSE).
