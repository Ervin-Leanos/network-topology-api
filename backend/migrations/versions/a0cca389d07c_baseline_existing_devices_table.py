"""Initial devices table.

Revision ID: a0cca389d07c
Revises:
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "a0cca389d07c"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "devices",

        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(always=True),
            primary_key=True
        ),

        sa.Column("hostname", sa.String(255)),
        sa.Column("ip_address", postgresql.INET()),
        sa.Column("mac_address", postgresql.MACADDR()),
        sa.Column("manufacturer", sa.Text()),
        sa.Column("device_type", sa.String(100)),
        sa.Column("status", sa.String(20)),

        sa.Column(
            "metadata",
            postgresql.JSONB(),
            nullable=False,
            server_default=sa.text("'{}'::jsonb")
        ),

        sa.Column(
            "first_seen",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()")
        ),

        sa.Column(
            "last_seen",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()")
        ),
    )


def downgrade() -> None:
    op.drop_table("devices")
