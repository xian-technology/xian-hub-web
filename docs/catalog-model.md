# Catalog Model

The hub models curated source ownership with three user-facing concepts:

- **Package**: the stable catalog identity for a source owner, product, library,
  standard, or example.
- **Release**: an immutable version of that package, pinned to a manifest hash
  and source hashes, with an optional repository commit or tag.
- **Artifact**: one immutable contract version included in a release.

This keeps the database model simple:

```mermaid
flowchart LR
  Package["Package"] --> Release["Release"]
  Release --> Artifact["Artifact"]
  Artifact --> Version["ContractVersion"]
```

## Why There Is No Bundle Table

Some owner repos, such as `xian-dex`, use a bundle manifest because a single
release deploys multiple contracts with roles, source paths, deploy order, and
default chi budgets. The hub still supports that shape, but the bundle is
treated as release metadata rather than a required catalog object.

For example:

- package: `xian-dex`
- release: `0.1.0`, pinned to `contract-bundle.json`, source commit, and
  manifest hash
- artifacts: `con_pairs`, `con_dex`, `con_dex_helper`, `con_lp_token`

Each artifact stores the manifest-facing details that matter for deployment and
verification: role, source path, source hash, deploy order, default chi, and
whether it deploys by default.

This avoids forcing simple one-contract packages to invent an extra bundle
layer, while still preserving enough structure for product-scale releases.

## Source Of Truth

The hub is not the source repository for curated contracts. It stores immutable
published snapshots for browsing, search, review, and deployment workflows.

- Standalone reusable contracts normally come from `xian-contracts`.
- Product systems, such as the DEX, come from their product repos.
- Network-level system packaging belongs in the network/config repo that owns
  that release surface.

Importers should verify pinned owner-repo manifests before writing package
release and artifact records.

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

## Tables

- `contract_packages` identify the source owner or product package.
- `contract_package_releases` identify pinned releases, including source repo,
  commit or tag, manifest path, and manifest hash.
- `contract_package_release_artifacts` link one package release to the immutable
  `contract_versions` that the hub displays and shares.

Page rendering reads from the hub database, not from live GitHub requests.

## Importing Owner Repos

Owner repos publish `xian.contract_bundle.v1` manifests when one release
contains one or more deployable contracts. The hub imports those manifests into
the simplified package model:

- manifest `name` becomes the package slug.
- manifest `version` becomes the package release version.
- manifest `source.repo`, `source.commit`, path, and manifest hash pin the
  release to an owner-repo snapshot.
- each manifest contract becomes a catalog contract version and one release
  artifact.

Run the local importer from the hub repo:

```bash
uv run python -m contracting_hub.services.contract_imports \
  ../xian-dex/contract-bundle.json
```

The import is intentionally idempotent. Re-importing the same manifest reuses
the existing rows. Re-importing a release with a different manifest hash, source
commit, contract source hash, or artifact metadata fails so published catalog
history remains append-only.

For declared platform requirements, owner manifests can include
`contracts[].metadata.platform_dependencies`. Imports preserve that declaration
on the immutable artifact and show it in the selected version's release notes.
Changing the declaration requires a new release identity; importing it does not
install a service or activate a node keeper. Historical source versions and notes
remain unchanged.

## Public discovery and downloads

The home page lists each package once, using the most recently published
complete public release. The package page at `/packages/<slug>?version=<version>`
resolves each artifact through its contract version ID. A hidden package,
release, contract or version makes that release unavailable. A missing version
in a link never falls back to another release.

The ZIP contains the original manifest bytes and the corresponding sources.
Reimport an identical manifest to enable downloads for pre-existing rows
that only have the manifest hash. A different hash needs a new release.

## Ownership and upgrades

Back up the database before applying migrations. A contract name is reserved
for its owning package and repository. Manual entries cannot be silently
claimed by an import. When another product uses a contract, reference the
owner and required version in its setup documentation.

The ownership migration archives the former `xian-contracts` XSC-0005 package
and assigns its two names to `xian-nft`. It keeps historical source versions,
ratings and contract URLs. Import the current NFT bundle after upgrading.
Other ambiguous histories are marked `!conflict` in `contracts.owner_package_slug`
and blocked from new publication pending an operator review of the original
manifests. Downgrading the schema does not republish a retired package.
