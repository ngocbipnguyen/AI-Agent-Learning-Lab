"""add owner_user_id to jobs

Revision ID: 897ebcef6fd0
Revises: 90e175eed443
Create Date: 2026-12-29 16:10:43.693108

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '897ebcef6fd0'
down_revision: Union[str, Sequence[str], None] = '90e175eed443'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade() -> None:
    with op.batch_alter_table("jobs") as batch_op:
        batch_op.add_column(
            sa.Column("owner_user_id", sa.String(), nullable=True)
        )
        batch_op.create_foreign_key(
            "fk_jobs_owner_user_id_users",
            "users",
            ["owner_user_id"],
            ["user_id"]
        )
        batch_op.create_index(
            "ix_jobs_owner_user_id",
            ["owner_user_id"],
            unique=False
        )


def downgrade() -> None:
    with op.batch_alter_table("jobs") as batch_op:
        batch_op.drop_index("ix_jobs_owner_user_id")
        batch_op.drop_constraint(
            "fk_jobs_owner_user_id_users",
            type_="foreignkey"
        )
        batch_op.drop_column("owner_user_id")
