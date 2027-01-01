"""add tool operations table

Revision ID: 566658520b3b
Revises: 897ebcef6fd0
Create Date: 2027-01-01 23:10:53.784064

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '566658520b3b'
down_revision: Union[str, Sequence[str], None] = '897ebcef6fd0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'tool_operations',
        sa.Column('operation_id', sa.String(), nullable=False),
        sa.Column('job_id', sa.String(), nullable=False),
        sa.Column('tool_name', sa.String(), nullable=False),
        sa.Column('status', sa.String(), nullable=False),
        sa.Column('result', sa.Text(), nullable=True),
        sa.Column('error', sa.Text(), nullable=True),
        sa.Column(
            'created_at',
            sa.DateTime(),
            server_default=sa.text('(CURRENT_TIMESTAMP)'),
            nullable=False
        ),
        sa.Column(
            'updated_at',
            sa.DateTime(),
            server_default=sa.text('(CURRENT_TIMESTAMP)'),
            nullable=False
        ),
        sa.ForeignKeyConstraint(['job_id'], ['jobs.job_id']),
        sa.PrimaryKeyConstraint('operation_id')
    )

    op.create_index(
        'ix_tool_operations_job_id',
        'tool_operations',
        ['job_id'],
        unique=False
    )


def downgrade() -> None:
    op.drop_index(
        'ix_tool_operations_job_id',
        table_name='tool_operations'
    )

    op.drop_table('tool_operations')
