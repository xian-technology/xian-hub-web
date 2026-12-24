"""Public package discovery, version-pinned navigation and source archives."""

import json
from io import BytesIO
from typing import TypedDict
from urllib.parse import urlencode
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from sqlmodel import Session

from contracting_hub.models import ContractPackageRelease as Release
from contracting_hub.models import ContractPackageReleaseArtifact as Artifact
from contracting_hub.repositories.contract_packages import public_releases
from contracting_hub.services.contract_imports import valid_source_path
from contracting_hub.services.contract_versions import build_source_hash
from contracting_hub.utils.meta import build_contract_detail_path


class Card(TypedDict):
    title: str
    summary: str
    kind: str
    href: str
    version: str
    count: str
    contracts: list[str]


class Item(TypedDict):
    name: str
    role: str
    optional: bool
    href: str
    digest: str
    chi: str
    requirements: str


class Version(TypedDict):
    label: str
    href: str
    selected: bool


class Package(Card):
    items: list[Item]
    versions: list[Version]
    repository: str
    documentation: str
    manifest_hash: str
    downloadable: bool
    commit: str


def release_path(slug: str, version: str) -> str:
    return f"/packages/{slug}?{urlencode({'version': version})}"


def _card(release: Release) -> Card:
    package = release.package
    count = len(release.artifacts)
    return Card(
        title=package.display_name,
        summary=package.short_summary,
        kind=package.kind.value.title(),
        href=release_path(package.slug, release.semantic_version),
        version=release.semantic_version,
        count="1 contract" if count == 1 else f"{count} contracts",
        contracts=[a.contract_version.contract.contract_name for a in ordered_artifacts(release)],
    )


def _matches(release: Release, query: str, kind: str) -> bool:
    package = release.package
    if kind and package.kind.value != kind:
        return False
    names = [a.contract_version.contract.contract_name for a in release.artifacts]
    text = " ".join(
        [
            package.slug,
            package.display_name,
            package.short_summary,
            package.long_description,
            *names,
        ]
    )
    return query.strip().casefold() in text.casefold()


def matching_releases(session: Session, query: str = "", kind: str = "") -> list[Release]:
    latest = {}
    for release in public_releases(session):
        latest.setdefault(release.package_id, release)
    return sorted(
        (r for r in latest.values() if _matches(r, query, kind)),
        key=lambda r: (r.package.kind.value != "product", r.package.display_name.casefold()),
    )


def catalog(session: Session, query: str = "", kind: str = "") -> list[Card]:
    return [_card(r) for r in matching_releases(session, query, kind)]


def _dependency_label(dependency: dict) -> str:
    version = dependency.get("protocol_version")
    protocol = f" v{version}" if version is not None else ""
    keeper = " + node keeper" if dependency.get("keeper_required") else ""
    return f"{dependency['contract']}{protocol}{keeper}"


def platform_dependencies(artifact: Artifact) -> list[dict]:
    metadata = artifact.manifest_metadata.get("metadata")
    if not isinstance(metadata, dict):
        return []
    dependencies = metadata.get("platform_dependencies")
    if not isinstance(dependencies, list):
        return []
    return [dep for dep in dependencies if isinstance(dep, dict) and dep.get("contract")]


def ordered_artifacts(release: Release) -> list[Artifact]:
    return sorted(release.artifacts, key=lambda a: (a.deploy_order, a.id))


def _item(artifact: Artifact) -> Item:
    version = artifact.contract_version
    contract = version.contract
    return Item(
        name=contract.contract_name,
        role=(artifact.role or "contract").replace("_", " ").capitalize(),
        optional=not artifact.deploy_default,
        href=build_contract_detail_path(contract.slug, semantic_version=version.semantic_version),
        digest=version.source_hash_sha256,
        chi=f"{artifact.default_chi:,}" if artifact.default_chi else "",
        requirements=", ".join(map(_dependency_label, platform_dependencies(artifact))),
    )


def select_release(
    session: Session, slug: str, version: str | None
) -> tuple[Release | None, list[Release]]:
    """Resolve the requested version and its public history in publication order."""
    releases = public_releases(session, slug)
    selected = next((r for r in releases if version is None or r.semantic_version == version), None)
    return selected, list(releases)


def detail(session: Session, slug: str, version: str | None = None) -> Package | None:
    selected, releases = select_release(session, slug, version)
    if selected is None:
        return None
    package = selected.package
    artifacts = ordered_artifacts(selected)
    return Package(
        **_card(selected),
        items=[_item(a) for a in artifacts],
        versions=[
            Version(
                label=r.semantic_version,
                href=release_path(slug, r.semantic_version),
                selected=r is selected,
            )
            for r in releases
        ],
        repository=selected.source_repository_url or package.source_repository_url or "",
        documentation=package.documentation_url or "",
        manifest_hash=selected.manifest_hash_sha256 or "",
        downloadable=bool(selected.manifest_text),
        commit=selected.source_commit or "",
    )


def download(session: Session, slug: str, version: str) -> bytes | None:
    """Recheck visibility and content at click time, including old release URLs."""
    releases = public_releases(session, slug, version=version, sources=True)
    return release_archive(releases[0]) if releases else None


def verified_source(artifact: Artifact) -> str | None:
    version = artifact.contract_version
    digest = build_source_hash(version.source_code)
    if digest != version.source_hash_sha256 or digest != artifact.source_hash_sha256:
        return None
    return version.source_code


def _archive_entry(path: str) -> ZipInfo:
    """Name a file without the current time, so a release always downloads as the same bytes."""
    entry = ZipInfo(path)
    entry.compress_type = ZIP_DEFLATED
    return entry


def release_archive(release: Release) -> bytes | None:
    if not release.manifest_text:
        return None
    if build_source_hash(release.manifest_text) != release.manifest_hash_sha256:
        return None
    # The importer validated this exact manifest. Check that the stored links
    # still describe all its members, even when two files have identical bytes.
    manifest = json.loads(release.manifest_text)
    expected = {
        (item["name"].strip(), item["path"].strip(), item["sha256"].strip().lower())
        for item in manifest["contracts"]
    }
    actual = {
        (a.contract_version.contract.contract_name, a.source_path, a.source_hash_sha256)
        for a in release.artifacts
    }
    if expected != actual:
        return None
    data = BytesIO()
    with ZipFile(data, "w", ZIP_DEFLATED) as archive:
        archive.writestr(_archive_entry("contract-bundle.json"), release.manifest_text)
        for artifact in release.artifacts:
            source = verified_source(artifact)
            if not valid_source_path(artifact.source_path or "") or source is None:
                return None
            archive.writestr(_archive_entry(artifact.source_path), source)
    return data.getvalue()
