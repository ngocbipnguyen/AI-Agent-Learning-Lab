"""add operation key to tool operations

Revision ID: 17d1b8397d0c
Revises: 566658520b3b
Create Date: 2027-01-01 23:36:22.049500

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '17d1b8397d0c'
down_revision: Union[str, Sequence[str], None] = '566658520b3b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade() -> None:
    op.add_column(
        'tool_operations',
        sa.Column('operation_key', sa.String(), nullable=True)
    )

    op.execute(
        "UPDATE tool_operations "
        "SET operation_key = operation_id "
        "WHERE operation_key IS NULL"
    )

    with op.batch_alter_table('tool_operations') as batch_op:
        batch_op.alter_column(
            'operation_key',
            existing_type=sa.String(),
            nullable=False
        )

    op.create_index(
        'ix_tool_operations_operation_key',
        'tool_operations',
        ['operation_key'],
        unique=False
    )


def downgrade() -> None:
    op.drop_index(
        'ix_tool_operations_operation_key',
        table_name='tool_operations'
    )

    op.drop_column('tool_operations', 'operation_key')
