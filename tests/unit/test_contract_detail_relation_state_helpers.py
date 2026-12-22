from __future__ import annotations

from contracting_hub.models import ContractRelationType
from contracting_hub.services.contract_detail import ContractDetailRelatedContractSummary
from contracting_hub.states.contract_detail import (
    _serialize_related_contracts,
)


def test_serialize_related_contracts_builds_public_detail_links_and_labels() -> None:
    payload = _serialize_related_contracts(
        [
            ContractDetailRelatedContractSummary(
                slug="vault",
                display_name="Vault",
                contract_name="con_vault",
                short_summary="Shared treasury settlement helpers.",
                relation_type=ContractRelationType.DEPENDS_ON,
                relation_label="Depends on",
                author_name="Treasury Team",
                primary_category_name="Treasury",
                latest_version_label="Latest 0.8.0",
            )
        ]
    )

    assert payload == [
        {
            "relation_label": "Depends on",
            "href": "/contracts/vault",
            "display_name": "Vault",
            "contract_name": "con_vault",
            "short_summary": "Shared treasury settlement helpers.",
            "author_label": "Treasury Team",
            "latest_version_label": "Latest 0.8.0",
        }
    ]
