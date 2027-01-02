"""add started_at to jobs

Revision ID: e17fdc640a31
Revises: 17d1b8397d0c
Create Date: 2027-01-02 16:52:39.872078

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e17fdc640a31'
down_revision: Union[str, Sequence[str], None] = '17d1b8397d0c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        'jobs',
        sa.Column('started_at', sa.DateTime(), nullable=True)
    )


def downgrade() -> None:
    op.drop_column('jobs', 'started_at')