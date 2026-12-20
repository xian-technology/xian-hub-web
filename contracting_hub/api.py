"""Public read-only API for selecting a package release and inspecting its files."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, Response
from pydantic import BaseModel
from sqlmodel import Session

from contracting_hub.database import session_scope
from contracting_hub.models import ContractPackageKind, PublicationStatus
from contracting_hub.repositories.contract_packages import public_releases
from contracting_hub.services.package_catalog import (
    Artifact,
    Release,
    matching_releases,
    ordered_artifacts,
    platform_dependencies,
    release_archive,
    select_release,
    verified_source,
)

api = FastAPI(title="Xian Hub", version="1.0.0", redoc_url=None)
PIN = "/packages/{slug}/releases/{version}"


def _session() -> Iterator[Session]:
    with session_scope() as session:
        yield session


Database = Annotated[Session, Depends(_session)]


class Summary(BaseModel):
    slug: str
    title: str
    summary: str
    kind: ContractPackageKind
    version: str
    status: PublicationStatus
    package_status: PublicationStatus
    contract_count: int
    manifest_sha256: str | None


class Results(BaseModel):
    total: int
    offset: int
    items: list[Summary]


class ContractFile(BaseModel):
    name: str
    version: str
    status: PublicationStatus
    contract_status: PublicationStatus
    role: str | None
    path: str | None
    sha256: str
    deploy_order: int
    deploy_default: bool
    default_chi: int | None
    platform_dependencies: list[dict]


class PackageRelease(Summary):
    versions: list[str]
    repository: str | None
    commit: str | None
    tag: str | None
    documentation: str | None
    archive_available: bool
    contracts: list[ContractFile]


class Source(ContractFile):
    package: str
    release: str
    source_code: str


def _summary(release: Release) -> Summary:
    package = release.package
    return Summary(
        slug=package.slug,
        title=package.display_name,
        summary=package.short_summary,
        kind=package.kind,
        version=release.semantic_version,
        status=release.status,
        package_status=package.status,
        contract_count=len(release.artifacts),
        manifest_sha256=release.manifest_hash_sha256,
    )


def _file(artifact: Artifact) -> ContractFile:
    version = artifact.contract_version
    return ContractFile(
        name=version.contract.contract_name,
        version=version.semantic_version,
        status=version.status,
        contract_status=version.contract.status,
        role=artifact.role,
        path=artifact.source_path,
        sha256=version.source_hash_sha256,
        deploy_order=artifact.deploy_order,
        deploy_default=artifact.deploy_default,
        default_chi=artifact.default_chi,
        platform_dependencies=platform_dependencies(artifact),
    )


@api.get("/packages")
def search(
    session: Database,
    query: Annotated[str, Query(max_length=256)] = "",
    kind: ContractPackageKind | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> Results:
    """Search the latest complete public release of each package."""
    releases = matching_releases(session, query, kind.value if kind else "")
    return Results(
        total=len(releases),
        offset=offset,
        items=[_summary(r) for r in releases[offset : offset + limit]],
    )


def _details(session: Session, slug: str, version: str | None) -> PackageRelease:
    selected, releases = select_release(session, slug, version)
    if selected is None:
        raise HTTPException(404, "Package release not found")
    return PackageRelease(
        **_summary(selected).model_dump(),
        versions=[r.semantic_version for r in releases],
        repository=selected.source_repository_url or selected.package.source_repository_url,
        commit=selected.source_commit,
        tag=selected.source_tag,
        documentation=selected.package.documentation_url,
        archive_available=bool(selected.manifest_text),
        contracts=[_file(a) for a in ordered_artifacts(selected)],
    )


@api.get("/packages/{slug}")
def latest(session: Database, slug: str) -> PackageRelease:
    """Resolve the latest release once, then use its exact version for further reads."""
    return _details(session, slug, None)


@api.get(PIN)
def pinned(session: Database, slug: str, version: str) -> PackageRelease:
    """Return one exact release, its deployment plan and declared dependencies."""
    return _details(session, slug, version)


def _with_sources(session: Session, slug: str, version: str) -> Release:
    rows = public_releases(session, slug, version=version, sources=True)
    if not rows:
        raise HTTPException(404, "Package release not found")
    return rows[0]


@api.get(PIN + "/contracts/{name}")
def source(session: Database, slug: str, version: str, name: str) -> Source:
    """Read the UTF-8 source pinned by the release after checking its SHA-256."""
    release = _with_sources(session, slug, version)
    for artifact in release.artifacts:
        if artifact.contract_version.contract.contract_name == name:
            code = verified_source(artifact)
            if code is None:
                raise HTTPException(409, "Stored source failed its integrity check")
            return Source(
                **_file(artifact).model_dump(), package=slug, release=version, source_code=code
            )
    raise HTTPException(404, "Contract not found in this release")


@api.get(
    PIN + "/archive",
    response_class=Response,
    responses={
        200: {"content": {"application/zip": {"schema": {"type": "string", "format": "binary"}}}}
    },
)
def archive(session: Database, slug: str, version: str) -> Response:
    """Download the original manifest and the corresponding verified sources."""
    release = _with_sources(session, slug, version)
    if not release.manifest_text:
        raise HTTPException(404, "Release archive unavailable")
    data = release_archive(release)
    if data is None:
        raise HTTPException(409, "Stored archive failed its integrity check")
    return Response(
        data,
        media_type="application/zip",
        headers={
            "Content-Disposition": f'attachment; filename="{slug}-{version}.zip"',
            "X-Content-Type-Options": "nosniff",
        },
    )
