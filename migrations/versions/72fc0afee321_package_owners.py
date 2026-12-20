"""Preserve original manifests and reserve each imported name for one package."""

import sqlalchemy as sa
from alembic import op

revision = "72fc0afee321"
down_revision = "31b8d04af1d2"
branch_labels = None
depends_on = None

LIBRARY = "https://github.com/xian-technology/xian-contracts"
NFT = "https://github.com/xian-technology/xian-nft"


def upgrade() -> None:
    op.add_column("contract_package_releases", sa.Column("manifest_text", sa.Text()))
    op.add_column("contracts", sa.Column("owner_package_slug", sa.String(128)))
    # Reserve existing names using their release history. Ambiguous histories
    # stay locked against publication until the operator resolves ownership.
    op.execute("""
        UPDATE contracts SET owner_package_slug = (
            SELECT CASE WHEN count(DISTINCT p.slug) > 1 THEN '!conflict' ELSE min(p.slug) END
            FROM contract_versions v
            JOIN contract_package_release_artifacts a ON a.contract_version_id = v.id
            JOIN contract_package_releases r ON a.release_id = r.id
            JOIN contract_packages p ON p.id = r.package_id
            WHERE v.contract_id = contracts.id
        )
    """)
    # Retain version IDs, hashes, stars and links when retiring the library copy.
    db = op.get_bind()
    db.execute(
        sa.text("""
        UPDATE contracts SET owner_package_slug = 'xian-nft', source_repository_url = :nft
        WHERE contract_name IN ('con_xsc005', 'con_xsc005_nft')
        AND source_repository_url IN (:library, :nft)
        AND id IN (
            SELECT v.contract_id FROM contract_versions v
            JOIN contract_package_release_artifacts a ON a.contract_version_id = v.id
            JOIN contract_package_releases r ON a.release_id = r.id
            JOIN contract_packages p ON p.id = r.package_id
            GROUP BY v.contract_id
            HAVING min(CASE WHEN (p.slug='xsc005' AND p.source_repository_url=:library)
                    OR (p.slug='xian-nft' AND p.source_repository_url=:nft) THEN 1 ELSE 0 END) = 1
        )
    """),
        {"nft": NFT, "library": LIBRARY},
    )
    db.execute(
        sa.text("""
        UPDATE contract_packages SET status='ARCHIVED'
        WHERE slug='xsc005' AND source_repository_url=:library
    """),
        {"library": LIBRARY},
    )


def downgrade() -> None:
    # Do not revive the obsolete publisher on a schema rollback.
    op.drop_column("contracts", "owner_package_slug")
    op.drop_column("contract_package_releases", "manifest_text")
