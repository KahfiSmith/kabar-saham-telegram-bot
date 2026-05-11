"""add telegram user preferences

Revision ID: 20260511_0003
Revises: 20260426_0002
Create Date: 2026-05-11
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20260511_0003"
down_revision: Union[str, None] = "20260426_0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "telegram_users",
        sa.Column("quiet_start_hour", sa.Integer(), server_default="21", nullable=False),
    )
    op.add_column(
        "telegram_users",
        sa.Column("quiet_end_hour", sa.Integer(), server_default="7", nullable=False),
    )
    op.add_column(
        "telegram_users",
        sa.Column("max_news_per_day", sa.Integer(), server_default="10", nullable=False),
    )


def downgrade() -> None:
    op.drop_column("telegram_users", "max_news_per_day")
    op.drop_column("telegram_users", "quiet_end_hour")
    op.drop_column("telegram_users", "quiet_start_hour")
