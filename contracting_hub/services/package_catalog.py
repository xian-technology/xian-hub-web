"""Public package discovery, version-pinned navigation and source archives."""

from io import BytesIO
from typing import TypedDict
from urllib.parse import urlencode
from zipfile import ZIP_DEFLATED, ZipFile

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


class Item(TypedDict):
    name: str
    role: str
    deployment: str
    href: str
    order: str
    digest: str
    chi: str
    requirements: str


class Version(TypedDict):
    label: str
    href: str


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


def catalog(session: Session, query: str = "", kind: str = "") -> list[Card]:
    latest = {}
    for release in public_releases(session):
        latest.setdefault(release.package_id, release)
    cards = [_card(r) for r in latest.values() if _matches(r, query, kind)]
    return sorted(cards, key=lambda card: (card["kind"] != "Product", card["title"].casefold()))


def _dependency_label(dependency: dict) -> str:
    version = dependency.get("protocol_version")
    protocol = f" v{version}" if version is not None else ""
    keeper = " + node keeper" if dependency.get("keeper_required") else ""
    return f"{dependency['contract']}{protocol}{keeper}"


def _requirements(artifact: Artifact) -> str:
    metadata = artifact.manifest_metadata.get("metadata")
    if not isinstance(metadata, dict):
        return ""
    dependencies = metadata.get("platform_dependencies")
    if not isinstance(dependencies, list):
        return ""
    return ", ".join(
        _dependency_label(dep)
        for dep in dependencies
        if isinstance(dep, dict) and dep.get("contract")
    )


def _item(artifact: Artifact) -> Item:
    version = artifact.contract_version
    contract = version.contract
    return Item(
        name=contract.contract_name,
        role=(artifact.role or "contract").replace("_", " ").capitalize(),
        deployment="Default" if artifact.deploy_default else "Optional",
        href=build_contract_detail_path(contract.slug, semantic_version=version.semantic_version),
        order=str(artifact.deploy_order),
        digest=version.source_hash_sha256,
        chi=str(artifact.default_chi or ""),
        requirements=_requirements(artifact),
    )


def detail(session: Session, slug: str, version: str | None = None) -> Package | None:
    releases = public_releases(session, slug)
    selected = next((r for r in releases if version is None or r.semantic_version == version), None)
    if selected is None:
        return None
    package = selected.package
    artifacts = sorted(selected.artifacts, key=lambda a: (a.deploy_order, a.id))
    return Package(
        **_card(selected),
        items=[_item(a) for a in artifacts],
        versions=[
            Version(label=r.semantic_version, href=release_path(slug, r.semantic_version))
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
    release = next(iter(releases), None)
    if release is None or not release.manifest_text:
        return None
    if build_source_hash(release.manifest_text) != release.manifest_hash_sha256:
        return None
    data = BytesIO()
    with ZipFile(data, "w", ZIP_DEFLATED) as archive:
        archive.writestr("contract-bundle.json", release.manifest_text)
        for artifact in release.artifacts:
            source = artifact.contract_version.source_code
            if (
                not valid_source_path(artifact.source_path or "")
                or build_source_hash(source) != artifact.source_hash_sha256
            ):
                return None
            archive.writestr(artifact.source_path, source)
    return data.getvalue()
