"""add idempotency key to jobs

Revision ID: 7a7818707d15
Revises: 71d145733c16
Create Date: 2026-12-28 15:30:17.731967

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '7a7818707d15'
down_revision: Union[str, Sequence[str], None] = '71d145733c16'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        'jobs',
        sa.Column('idempotency_key', sa.String(), nullable=True)
    )

    op.create_index(
        op.f('ix_jobs_idempotency_key'),
        'jobs',
        ['idempotency_key'],
        unique=True
    )


def downgrade() -> None:
    op.drop_index(
        op.f('ix_jobs_idempotency_key'),
        table_name='jobs'
    )

    op.drop_column('jobs', 'idempotency_key')
