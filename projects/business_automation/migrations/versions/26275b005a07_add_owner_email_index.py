"""add owner email index

Revision ID: 26275b005a07
Revises: cf5fb2c1e22e
Create Date: 2026-12-24 15:56:01.767442

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '26275b005a07'
down_revision: Union[str, Sequence[str], None] = 'cf5fb2c1e22e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index(
        "ix_tickets_owner_email",
        "tickets",
        ["owner_email"],
        unique=False
    )


def downgrade() -> None:
    op.drop_index(
        "ix_tickets_owner_email",
        table_name="tickets"
    )
