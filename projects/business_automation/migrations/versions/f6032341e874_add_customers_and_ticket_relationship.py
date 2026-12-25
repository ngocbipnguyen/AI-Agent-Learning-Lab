"""add customers and ticket relationship

Revision ID: f6032341e874
Revises: 26275b005a07
Create Date: 2026-12-24 22:37:00.902259

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f6032341e874'
down_revision: Union[str, Sequence[str], None] = '26275b005a07'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create customers table if it does not exist
    bind = op.get_bind()

    if not sa.inspect(bind).has_table("customers"):
        op.create_table(
            "customers",
            sa.Column("customer_id", sa.String(), nullable=False),
            sa.Column("email", sa.String(), nullable=False),
            sa.PrimaryKeyConstraint("customer_id"),
            sa.UniqueConstraint("email")
        )

    # 2. Add temporary nullable column
    op.add_column(
        "tickets",
        sa.Column("customer_id", sa.String(), nullable=True)
    )

    # 3. Migrate existing owner_email data
    import uuid

    bind = op.get_bind()

    owner_emails = bind.execute(
        sa.text("SELECT DISTINCT owner_email FROM tickets")
    ).fetchall()

    for row in owner_emails:
        owner_email = row[0]
        customer_id = str(uuid.uuid4())

        bind.execute(
            sa.text("""
                INSERT INTO customers (customer_id, email)
                VALUES (:customer_id, :email)
            """),
            {
                "customer_id": customer_id,
                "email": owner_email
            }
        )

        bind.execute(
            sa.text("""
                UPDATE tickets
                SET customer_id = :customer_id
                WHERE owner_email = :email
            """),
            {
                "customer_id": customer_id,
                "email": owner_email
            }
        )

    # 4. Enforce NOT NULL and Foreign Key
    with op.batch_alter_table("tickets") as batch_op:
        batch_op.alter_column(
            "customer_id",
            existing_type=sa.String(),
            nullable=False
        )

        batch_op.create_foreign_key(
            "fk_tickets_customer_id_customers",
            "customers",
            ["customer_id"],
            ["customer_id"]
        )


def downgrade() -> None:
    with op.batch_alter_table("tickets") as batch_op:
        batch_op.drop_constraint(
            "fk_tickets_customer_id_customers",
            type_="foreignkey"
        )
        batch_op.drop_column("customer_id")

    op.drop_table("customers")