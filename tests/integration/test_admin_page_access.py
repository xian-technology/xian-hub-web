from __future__ import annotations

import pytest
import sqlalchemy as sa
from reflex import constants
from reflex.istate.data import RouterData
from reflex.model import ModelRegistry
from sqlmodel import Session

from contracting_hub.models import Category, Contract, PublicationStatus, User, UserRole
from contracting_hub.services.auth import login_user, register_user
from contracting_hub.states.admin_catalog_operations import AdminCatalogOperationsState
from contracting_hub.states.admin_contract_editor import AdminContractEditorState
from contracting_hub.states.admin_contract_relations import AdminContractRelationManagerState
from contracting_hub.states.admin_contract_versions import AdminContractVersionManagerState
from contracting_hub.states.admin_contracts import AdminContractsState

ADMIN_PAGES = [
    AdminContractsState,
    AdminContractEditorState,
    AdminContractVersionManagerState,
    AdminContractRelationManagerState,
    AdminCatalogOperationsState,
]


@pytest.fixture
def engine(monkeypatch) -> sa.Engine:
    engine = sa.create_engine("sqlite:///:memory:")
    ModelRegistry.get_metadata().create_all(engine)
    for state in ADMIN_PAGES:
        name = state.__module__.rsplit(".", 1)[-1]
        for package in ("states", "services"):
            monkeypatch.setattr(
                f"contracting_hub.{package}.{name}.session_scope", lambda: Session(engine)
            )
    with Session(engine) as session:
        session.add(Category(slug="internal", name="Unreleased Vault"))
        session.add(
            Contract(
                slug="secret",
                contract_name="con_secret",
                display_name="Unreleased Vault",
                short_summary="Not public.",
                long_description="Not public.",
                author_label="Core",
                status=PublicationStatus.DRAFT,
            )
        )
        session.commit()
    return engine


def _open_page(page: type, engine: sa.Engine, role: UserRole):
    with Session(engine) as session:
        user: User = register_user(
            session=session, email="eve@example.com", username="eve", password="long enough"
        )
        user.role = role
        session.commit()
        login = login_user(session=session, email="eve@example.com", password="long enough")
    state = page(_reflex_internal_init=True)
    router_data = {
        constants.RouteVar.PATH: "/admin/contracts/secret",
        constants.RouteVar.ORIGIN: "/admin/contracts/secret",
        constants.RouteVar.QUERY: {"slug": "secret"},
        constants.RouteVar.HEADERS: {"origin": "http://localhost:3000"},
    }
    object.__setattr__(state, "router_data", router_data)
    object.__setattr__(state, "router", RouterData.from_router_data(router_data))
    state.auth_session_token = login.session_token
    state.load_page()
    return state


@pytest.mark.parametrize("page", ADMIN_PAGES)
def test_a_registered_user_cannot_load_admin_data(engine, page) -> None:
    state = _open_page(page, engine, UserRole.USER)

    assert "Unreleased Vault" not in str(state.dict())
    assert state.load_state == "error"
    assert state.load_error_message == "You do not have permission to perform this action."


@pytest.mark.parametrize("page", ADMIN_PAGES)
def test_an_administrator_loads_admin_data(engine, page) -> None:
    state = _open_page(page, engine, UserRole.ADMIN)

    assert state.load_state == "ready"
    assert "Unreleased Vault" in str(state.dict())
