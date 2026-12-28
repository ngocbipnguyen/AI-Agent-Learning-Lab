"""add request hash to jobs

Revision ID: c3cb2a3ba192
Revises: 7a7818707d15
Create Date: 2026-12-28 15:46:44.289195

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c3cb2a3ba192'
down_revision: Union[str, Sequence[str], None] = '7a7818707d15'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        'jobs',
        sa.Column('request_hash', sa.String(), nullable=True)
    )


def downgrade() -> None:
    op.drop_column('jobs', 'request_hash')
