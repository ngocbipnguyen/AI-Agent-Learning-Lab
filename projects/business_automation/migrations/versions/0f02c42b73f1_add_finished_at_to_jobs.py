"""add finished_at to jobs

Revision ID: 0f02c42b73f1
Revises: e17fdc640a31
Create Date: 2027-01-02 17:00:06.755257

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0f02c42b73f1'
down_revision: Union[str, Sequence[str], None] = 'e17fdc640a31'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        'jobs',
        sa.Column('finished_at', sa.DateTime(), nullable=True)
    )


def downgrade() -> None:
    op.drop_column('jobs', 'finished_at')