"""add priority to tickets

Revision ID: cf5fb2c1e22e
Revises: d4e211f75981
Create Date: 2026-12-23 16:09:28.324377

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'cf5fb2c1e22e'
down_revision: Union[str, Sequence[str], None] = 'd4e211f75981'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "tickets",
        sa.Column(
            "priority",
            sa.String(),
            nullable=False,
            server_default="normal"
        )
    )


def downgrade() -> None:
    op.drop_column("tickets", "priority")
