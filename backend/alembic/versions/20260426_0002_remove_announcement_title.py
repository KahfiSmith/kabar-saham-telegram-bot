"""remove announcement title

Revision ID: 20260426_0002
Revises: 20260415_0001
Create Date: 2026-04-26
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20260426_0002"
down_revision: Union[str, None] = "20260415_0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_column("announcements", "title")


def downgrade() -> None:
    op.add_column("announcements", sa.Column("title", sa.String(length=255), nullable=False, server_default=""))
    op.alter_column("announcements", "title", server_default=None)
