"""Publish the curated workspace selection as a single transaction."""

import argparse
from pathlib import Path

from sqlmodel import Session

from contracting_hub.database import session_scope
from contracting_hub.repositories import ContractPackageRepository
from contracting_hub.services.contract_imports import import_contract_bundle_manifest

# Editorial copy only. Versions, deployment plans and all code come from owner bundles.
ENTRIES = {
    "xian-dex": (
        "product",
        "Swap tokens and provide liquidity with the SnakX automated market maker.",
    ),
    "xian-nft": (
        "product",
        "Mint and trade NFTs with the PixelSnek marketplace and XSC-0005 checker.",
    ),
    "xian-stable-protocol": (
        "product",
        "Run a collateral-backed stable token with vaults, price feeds and savings.",
    ),
    "xian-names": (
        "product",
        "Give accounts readable names, for a year or forever, and trade them by auction or offer.",
    ),
    "xian-dao": (
        "product",
        "Hold funds together and decide by vote what happens with them.",
    ),
    "xian-contracts/contracts/staking": (
        "standalone",
        "Manage staking pools with funded rewards and custody accounting.",
    ),
    "xian-contracts/contracts/reflection-token": (
        "standalone",
        "Candidate, needs deeper testing: launch a token that shares its transfer fees "
        "with its holders.",
    ),
}


def publish(session: Session, workspace: Path) -> None:
    packages = ContractPackageRepository(session)
    with session.begin():
        for directory, (kind, summary) in ENTRIES.items():
            report = import_contract_bundle_manifest(
                session=session,
                manifest_path=workspace / directory / "contract-bundle.json",
                package_kind=kind,
                auto_commit=False,
            )
            package = packages.get_package_by_slug(report.package_slug)
            repo, _, folder = directory.partition("/")
            owner = f"https://github.com/xian-technology/{repo}"
            if package.source_repository_url != owner or package.slug != Path(directory).name:
                raise ValueError(f"Unexpected package owner or slug for {directory}")
            package.short_summary = summary
            package.documentation_url = owner + (
                f"/tree/main/{folder}#readme" if folder else "#readme"
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "workspace", type=Path, help="Local directory containing the sibling repositories."
    )
    args = parser.parse_args()
    with session_scope() as session:
        publish(session, args.workspace.resolve())
    print(f"Imported {len(ENTRIES)} packages from {args.workspace.resolve()}.")


if __name__ == "__main__":
    main()
