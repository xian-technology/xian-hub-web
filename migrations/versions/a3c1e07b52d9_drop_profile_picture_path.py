"""Drop the path of the uploaded profile picture, which no page ever showed."""

import sqlalchemy as sa
from alembic import op

revision = "a3c1e07b52d9"
down_revision = "72fc0afee321"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_column("profiles", "avatar_path")


def downgrade() -> None:
    op.add_column("profiles", sa.Column("avatar_path", sa.String(500)))
