"""Public HTTP API against the real Reflex mount and manifest importer."""

import hashlib
import io
import json
from zipfile import ZipFile

import pytest
import sqlalchemy as sa
from reflex.model import ModelRegistry
from sqlmodel import Session, select
from starlette.applications import Starlette
from starlette.testclient import TestClient

from contracting_hub import database
from contracting_hub.app import app
from contracting_hub.models import (
    Contract,
    ContractPackage,
    ContractPackageRelease,
    ContractVersion,
    PublicationStatus,
)
from contracting_hub.services.contract_imports import import_contract_bundle_manifest

BASE = "/api/v1/packages"
PIN = BASE + "/market/releases/1.0.0"


@pytest.fixture
def hub(tmp_path, monkeypatch):
    engine = sa.create_engine(f"sqlite:///{tmp_path / 'api.db'}")
    ModelRegistry.get_metadata().create_all(engine)
    monkeypatch.setattr(database, "get_engine", lambda: engine)
    manifest = tmp_path / "contract-bundle.json"
    with Session(engine) as session:
        for version in ("1.0.0", "2.0.0+build.1"):
            entries = []
            for name, order in [("con_router", 20), ("con_pairs", 10)]:
                source = f'@export\r\ndef label():\r\n    return "{version}"\r\n'.encode()
                path = name + ".py"
                (tmp_path / path).write_bytes(source)
                entries.append(
                    dict(
                        name=name,
                        path=path,
                        role=name[4:],
                        deploy_order=order,
                        deploy_default=order == 10,
                        sha256=hashlib.sha256(source).hexdigest(),
                        metadata={
                            "platform_dependencies": [
                                {"contract": "clock", "keeper_required": True}
                            ]
                        },
                    )
                )
            manifest.write_text(
                json.dumps(
                    dict(
                        schema="xian.contract_bundle.v1",
                        schema_version=1,
                        name="market",
                        display_name="Market",
                        version=version,
                        description="Swap tokens",
                        source={"repo": "https://example.org/market"},
                        contracts=entries,
                    )
                )
            )
            import_contract_bundle_manifest(session=session, manifest_path=manifest)
    with TestClient(app.api_transformer(Starlette())) as client:
        yield client, engine
    engine.dispose()


def test_catalog_search_and_history(hub):
    client, _ = hub
    response = client.get(BASE, params={"query": "CON_PAIRS", "kind": "product", "limit": 1})
    assert response.status_code == 200
    page = response.json()
    assert page["total"] == 1
    assert page["items"][0]["slug"] == "market"
    assert page["items"][0]["version"] == "2.0.0+build.1"
    assert client.get(BASE + "?offset=1").json()["items"] == []
    assert client.get(BASE + "?kind=example").json()["total"] == 0
    assert client.get(BASE + "?limit=101").status_code == 422
    assert client.get(BASE + "?kind=nonsense").status_code == 422
    assert client.post(BASE).status_code == 405
    latest = client.get(BASE + "/market").json()
    assert latest["versions"] == ["2.0.0+build.1", "1.0.0"]
    assert client.get(BASE + "/market/releases/2.0.0%2Bbuild.1").json() == latest
    assert client.get(BASE + "/market/releases/9.9.9").status_code == 404
    assert client.get("/api/v1/openapi.json").status_code == 200
    assert client.get("/api/v1/no-such-page").status_code == 404


def test_pinned_sources_and_verified_archive(hub):
    client, _ = hub
    release = client.get(PIN).json()
    assert release["version"] == "1.0.0"
    assert "source_code" not in str(release)
    assert [a["name"] for a in release["contracts"]] == ["con_pairs", "con_router"]
    item = release["contracts"][1]
    assert item["deploy_default"] is False
    assert item["platform_dependencies"] == [{"contract": "clock", "keeper_required": True}]
    source = client.get(PIN + "/contracts/con_router").json()
    assert "1.0.0" in source["source_code"] and "\r\n" in source["source_code"]
    assert source["sha256"] == item["sha256"]
    assert client.get(PIN + "/contracts/con_unknown").status_code == 404
    response = client.get(PIN + "/archive")
    assert response.headers["content-type"] == "application/zip"
    with ZipFile(io.BytesIO(response.content)) as archive:
        assert (
            hashlib.sha256(archive.read("contract-bundle.json")).hexdigest()
            == release["manifest_sha256"]
        )
        assert archive.read(item["path"]) == source["source_code"].encode()


@pytest.mark.parametrize(
    "model", [Contract, ContractVersion, ContractPackage, ContractPackageRelease]
)
def test_hidden_content_cannot_be_read_through_any_endpoint(hub, model):
    client, engine = hub
    with Session(engine) as session:
        row = session.exec(select(model).order_by(model.id)).first()
        row.status = PublicationStatus.DRAFT
        session.commit()
    for path in (PIN, PIN + "/contracts/con_pairs", PIN + "/archive"):
        assert client.get(path).status_code == 404
    assert "1.0.0" not in client.get(BASE + "/market").text


def test_integrity_failures_never_serve_mismatched_bytes(hub):
    client, engine = hub
    with Session(engine) as session:
        row = session.exec(select(ContractVersion).order_by(ContractVersion.id)).first()
        row.source_code += "\n# changed"
        session.commit()
    assert client.get(PIN + "/contracts/con_router").status_code == 409
    assert client.get(PIN + "/archive").status_code == 409


def test_changed_member_path_breaks_archive_integrity(hub):
    client, engine = hub
    with Session(engine) as session:
        release = session.exec(
            select(ContractPackageRelease).order_by(ContractPackageRelease.id)
        ).first()
        release.artifacts[0].source_path = "wrong.py"
        session.commit()
    assert client.get(PIN + "/archive").status_code == 409


def test_reports_deprecated_contract_version(hub):
    client, engine = hub
    with Session(engine) as session:
        session.exec(
            select(ContractVersion).order_by(ContractVersion.id)
        ).first().status = PublicationStatus.DEPRECATED
        session.commit()
    assert client.get(PIN).json()["contracts"][1]["status"] == "deprecated"


def test_legacy_release_keeps_its_sources_without_a_manifest(hub):
    client, engine = hub
    with Session(engine) as session:
        release = session.exec(
            select(ContractPackageRelease).order_by(ContractPackageRelease.id)
        ).first()
        release.manifest_text = None
        session.commit()
    assert client.get(PIN).json()["archive_available"] is False
    assert client.get(PIN + "/archive").status_code == 404
    assert client.get(PIN + "/contracts/con_pairs").status_code == 200
