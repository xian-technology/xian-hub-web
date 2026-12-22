from contracting_hub.services.contract_detail import build_empty_contract_detail_snapshot
from contracting_hub.states import contract_detail
from contracting_hub.states.contract_detail import ContractDetailState


def test_the_open_view_survives_a_version_switch_but_not_another_contract(monkeypatch) -> None:
    state = ContractDetailState(_reflex_internal_init=True)
    slug = "escrow"
    monkeypatch.setattr(
        contract_detail,
        "load_public_contract_detail_snapshot_safe",
        lambda **_: build_empty_contract_detail_snapshot(slug=slug),
    )

    state.load_page()
    assert state.view == "source"

    state.show_view("changes")
    state.load_page()
    assert state.view == "changes"

    slug = "vault"
    state.load_page()
    assert state.view == "source"
