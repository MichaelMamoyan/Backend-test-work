"""add_full_name_to_user

Revision ID: b755f18ecf8f
Revises: 521279c5204b
Create Date: 2026-07-02 12:46:45.854906

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b755f18ecf8f'
down_revision: Union[str, Sequence[str], None] = '521279c5204b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        'users',
        sa.Column(
            'full_name',
            sa.String(length=255),
            nullable=False,
            server_default='',
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('users', 'full_name')
