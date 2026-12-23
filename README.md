# Xian Hub

`xian-hub-web` is the package catalog for Xian. Search the
homepage by product, purpose or included contract. Open a release to review
deployment order, roles, optional contracts, platform requirements and hashes.
**Contracts** opens the individual source search, version diffs, lint results,
ratings and Playground links.

The Reflex app stores immutable contract versions in SQLite. Package releases
link to these versions and preserve the original manifest. A ZIP combines that
manifest with the referenced sources on demand. Product applications, tests and
bootstrap tools stay in the owner repositories. Imports use the shared linter
and native IR validator for `xian_vm_v2`.

## Catalog Flow

```mermaid
flowchart LR
  Developer["Developer or admin"] --> UI["Reflex web UI"]
  UI --> Services["Domain services"]
  Services --> Repositories["Repositories"]
  Repositories --> SQLite["SQLite and FTS5"]
  Services --> Linter["xian-linter adapter"]
  UI --> Playground["Browser playground share link"]
  SQLite --> Search["Search and catalog views"]
```

## Quick Start

```bash
# Project + dev dependencies
uv sync --extra dev

# Playwright browsers (used by e2e tests)
uv run playwright install chromium

# Environment config
cp .env.example .env

# Database initialization and migration
uv run alembic upgrade head

# Optional local catalog from reviewed sibling checkouts
uv run python -m contracting_hub.services.showcase ..

# Dev server (defaults to http://localhost:3000)
uv run reflex run
```

The showcase publishes DEX, NFT, Stable Protocol, Nameservice, Staking and
XSC-0001 in one transaction. It requires the corresponding sibling repositories.
It updates editorial summaries and documentation links on repeat runs.
Use the individual importer below to curate a different selection.

To generate static frontend files (routing and backend configuration are
required separately):

```bash
uv run reflex export --no-zip
```

For supported production hosting, run the frontend and backend together behind
an HTTPS reverse proxy with WebSocket forwarding:

```bash
uv run reflex run --env prod --single-port --frontend-port 8001 --backend-port 8001
```

The app's production adapter serves declared dynamic package, contract, developer and
admin page documents with HTTP 200. It uses the existing page registry and
canonical identifier rules; it does not rewrite response bodies or change
authorization. Unknown routes/assets retain their error status, non-read methods
retain their method handling, and JSON requests are not promoted to documents.
HTTP 200 identifies a declared page route, not the existence of its database
resource: an unknown contract slug or username still loads the client shell,
which displays the application's not-found view.
Absent or wildcard `Accept` permits HTML; a more specific HTML refusal wins.
Responses vary on `Accept`, preserving existing cache variation.

An export is a build artifact, not a complete hosting configuration. Reflex's
plain static-file frontend server returns HTTP 404 for dynamic page paths even
when the browser router renders them. If hosting exports separately, configure
HTML document fallback only for the declared app routes, keep missing assets and
unknown routes as errors, and connect the deployed backend/WebSocket endpoint.
Use the single-port command above when that routing policy is not supplied by
your host; a blanket fallback returning HTTP 200 for every path is unsuitable.

## Read-only catalog API

FastAPI runs in the Reflex backend process. Use the backend origin in development
(default `http://127.0.0.1:8000`) or the same origin as the site in single-port
mode. Forward `/api/v1/` to that process. The API needs no node or wallet.
Open `/api/v1/docs` for interactive documentation or `/api/v1/openapi.json`
for schemas.

```bash
hub=http://127.0.0.1:8001
curl -fsSG "$hub/api/v1/packages" --data-urlencode 'query=con_pairs'
curl -fsS "$hub/api/v1/packages/xian-dex"
```

| GET path below `/api/v1/packages` | Result |
| --- | --- |
| Collection root | Latest complete public releases. Filter by `query` and `kind`, page with `limit` (1–100) and `offset`. |
| `/{slug}` | Latest public release, available versions and deployment plan |
| `/{slug}/releases/{version}` | Exact package release, members, requirements and hashes |
| `/{slug}/releases/{version}/contracts/{name}` | Verified UTF-8 source in JSON, including the member version |
| `/{slug}/releases/{version}/archive` | ZIP with original manifest and verified sources |

Latest follows publication order. Public results include deprecated records.
Check statuses at each level and pin a package version before reading source.
A private member hides the entire release. A missing or hidden release, missing
member or unavailable archive returns 404. Damaged stored bytes return 409.
Verify the manifest and member hashes against your pin and run
`xian contract bundle validate contract-bundle.json` in the extracted directory.

## Principles

- **Curated, append-only catalog.** Contract versions are immutable
  snapshots; new releases create new rows. History is never rewritten.
- **Presentation, not source ownership.** The hub presents curated releases
  from their canonical owner repos. Reusable standalone packages may come
  from `xian-contracts`; product-owned systems such as the DEX stay in their
  product repos and are imported from pinned manifests.
- **Search is first-class.** SQLite FTS5 indexes contract names,
  descriptions, authors, tags, and categories. The catalog UX is built
  around it.
- **Browser playground handoff.** Open the selected immutable source version
  in the playground editor through its `#w=` workspace link. The source stays
  in the URL fragment and is not automatically deployed. No login is required.
- **Adapters around external integrations.** The contract linter and storage
  layer sit behind adapters under `integrations/`.
- **Custom auth, no Reflex Enterprise.** Email / password sessions with
  secure cookies; no third-party identity provider. Within 15 minutes an
  account accepts 10 failed sign-ins and a connection 20; after that the hub
  refuses without checking the password. The counters live in the backend
  process, so a restart clears them and several backend processes count
  separately. Anyone who knows an email address can use up its attempts; open
  sessions stay signed in. Add a per-address limit in the reverse proxy.
- **Layered code.** `pages/` and `states/` orchestrate the UI; business
  logic lives in `services/`; data access lives in `repositories/`.
  Models stay thin.

## Capabilities

- browse and search curated Xian contracts (full-text search,
  category / tag filters, multiple sort orders)
- inspect contracts with syntax-highlighted Python source, version
  diffs, lint reports, and related-contract navigation
- developer engagement: star contracts, submit ratings, open source versions
  in the playground
- admin workspace: create / edit contracts, publish versions, map
  relations, curate featured content
- discover developers through their published contracts, stars, and ratings

## Source Ownership and Imports

The hub should not be the canonical source repository for curated contracts.
It is the public registry and review surface. Source ownership stays with the
repo that naturally owns the release cycle:

- `xian-contracts` owns reusable standalone contract packages, standards,
  adapters, and examples.
- Product repos own tightly coupled product systems, for example
  `xian-dex` owns its contracts, frontend, bootstrap script, tests, and
  `contract-bundle.json`.
- Network-level system packaging belongs outside the hub, for example in
  `xian-configs`.

For a live hub, adding a contract should normally start in the owner repo:

- Add reusable standalone contracts to `xian-contracts` under
  `contracts/<package-name>/`, with package docs, tests or explicit test-gap
  notes, and a package-local `contract-bundle.json`.
- Add product-owned contract systems to the product repo that owns the release
  lifecycle, for example `xian-dex`, `xian-nft`, or `xian-stable-protocol`.
- Use direct manual hub admin entry only for drafts, emergency curation, or
  temporary review entries. A manually entered contract is not the canonical
  source unless it is later moved into an owner repo and imported from a pinned
  manifest.

A contract name belongs to one package and repository. Publish later versions
through that owner. The Hub rejects a second owner even if the source matches.
An imported contract cannot be renamed, moved to a different source repository
or given a manual version from the admin editor.

The hub imports from those owners into SQLite as immutable release snapshots.
For declared platform requirements, owner manifests can include
`contracts[].metadata.platform_dependencies`. Imports preserve that declaration
on the immutable artifact and show it in the selected version's release notes.
Changing the declaration requires a new release identity; importing it does not
install a service or activate a node keeper. Historical source versions and notes
remain unchanged.

Package and release metadata model both standalone contracts and product-scale
systems:

- `contract_packages` identify the source owner or product package.
- `contract_package_releases` identify pinned releases, including source repo,
  commit or tag, manifest path, and manifest hash.
- `contract_package_release_artifacts` link one package release to the immutable
  `contract_versions` that the hub displays and shares.

For a DEX-style repo, `contract-bundle.json` is the import contract: the hub
verifies the manifest hash and per-contract source hashes, then stores the
corresponding source snapshots and artifact links. Page rendering reads from
the hub database, not from live GitHub requests.

```bash
uv run python -m contracting_hub.services.contract_imports \
  ../xian-dex/contract-bundle.json
```

For `xian-contracts`, import the package manifest for the package you want to
publish:

```bash
uv run python -m contracting_hub.services.contract_imports \
  ../xian-contracts/contracts/nameservice/contract-bundle.json \
  --package-kind standalone
```

The importer currently supports local `xian.contract_bundle.v1` manifests. It
creates or reuses the package, release, contracts, contract versions, and
release artifacts in one transaction, and rejects hash or release conflicts
instead of silently changing existing snapshots.

See [`docs/catalog-model.md`](docs/catalog-model.md) for the package / release /
artifact distinction and how bundle-style manifests map into the simplified
database model.

## Production Storage

SQLite is the default and is sufficient for the expected hub workload: small
curated release data, catalog search, admin curation, and ratings. Production
deployments should put the SQLite database and upload
directory on persistent storage and back them up. Move to Postgres only if the
hub needs multi-writer operational scale, external BI access, or stronger
managed database operations than a single-server SQLite deployment provides.

## Tech Stack

| Layer            | Tool                  | Version            |
| ---------------- | --------------------- | ------------------ |
| Runtime          | Python                | 3.14               |
| Framework        | Reflex                | >=0.9.6.post1,<0.10 |
| Catalog API      | FastAPI             | 0.168.x            |
| ORM              | SQLModel              | 0.0.x              |
| Database         | SQLite (FTS5)         | 3.52+              |
| Migrations       | Alembic               | 1.18+              |
| Contract linting | `xian-tech-linter`    | >=0.6.0,<1         |
| Xian SDK         | `xian-tech-py`        | >=0.8.0,<1         |
| Tests            | `pytest`, Playwright  | 9.x / 1.58+        |
| Lint / format    | Ruff                  | 0.15+              |

## Key Directories

- `contracting_hub/` — Reflex app:
  - `app.py`, `contracting_hub.py` — app assembly and route registration.
  - `config.py`, `theme.py` — runtime settings, Radix theme and stylesheet list.
  - `pages/`, `components/`, `states/` — route-level pages, reusable UI,
    state machines.
  - `models/` — SQLModel schema definitions.
  - `repositories/` — data-access layer.
  - `services/` — domain logic (auth, search, diffs, ratings).
  - `integrations/` — external adapters (`xian-linter`, playground,
    storage).
  - `admin/` — admin workspace pages.
  - `utils/` — helpers and shared metadata.
- `tests/` — `unit/`, `integration/`, `e2e/` (Playwright).
- `migrations/` — Alembic migration scripts.
- `assets/` — `hub.css` (design tokens, layout, light and dark themes,
  animations), self-hosted fonts and the favicon.
- `uploads/`, `uploaded_files/` — runtime upload areas.
- `rxconfig.py` — Reflex runtime configuration.
- `pyproject.toml`, `uv.lock`, `alembic.ini` — packaging, dependency
  lock, migration config.

## Configuration

Key environment variables (full list in `.env.example`):

- `CONTRACTING_HUB_ENV` — `development` or `production`
- `CONTRACTING_HUB_DB_PATH` — SQLite database file path
- `CONTRACTING_HUB_BOOTSTRAP_ADMIN_*` — optional admin seed credentials
- `CONTRACTING_HUB_PLAYGROUND_URL` — browser playground base URL (default
  `http://127.0.0.1:3210`, the sibling playground’s `npm run serve` port).
  Run the playground separately or set this to your static deployment URL.
  Oversized sources remain available through Download source for pasting into
  the playground; the hub does not truncate or automatically deploy source.

Programmatic `load_settings(environ=...)` calls use the supplied mapping over
the dotenv file. An empty mapping uses dotenv values and defaults; omitting the
mapping reads the process environment.

## Validation

```bash
ruff check .
ruff format --check .

pytest -x -q --timeout=30                          # full suite
pytest -x -q --timeout=30 tests/unit
pytest -x -q --timeout=30 tests/integration
pytest -x -q --timeout=30 tests/e2e
pytest --cov=contracting_hub --cov-report=term-missing --cov-fail-under=80
```

## Releases

Pushing a `vX.Y.Z` tag runs the release workflow. It validates that
`pyproject.toml` matches the tag, runs Ruff, unit tests, and Reflex export,
builds the Python distributions, and creates the GitHub Release with those
artifacts.

## Related Docs

- [`../xian-linter/README.md`](../xian-linter/README.md) — contract linter consumed by the hub
- [`../xian-py/README.md`](../xian-py/README.md) — Python SDK used by the Xian ecosystem
- [`../xian-playground-web/README.md`](../xian-playground-web/README.md) — browser playground opened through source-only workspace links
