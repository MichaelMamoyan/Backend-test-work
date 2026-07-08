"""seed test data

Создаёт тестового пользователя с счётом и тестового администратора.

Revision ID: a1b2c3d4e5f6
Revises: b755f18ecf8f
Create Date: 2026-07-07 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

from app.core.security import get_password_hash


# revision identifiers, used by Alembic.
revision: str = 'a1b2c3d4e5f6'
down_revision: Union[str, Sequence[str], None] = 'b755f18ecf8f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# Учётные данные по умолчанию (продублированы в README)
TEST_USER_EMAIL = "user@example.com"
TEST_USER_PASSWORD = "user123"
TEST_ADMIN_EMAIL = "admin@example.com"
TEST_ADMIN_PASSWORD = "admin123"


def upgrade() -> None:
    """Upgrade schema."""
    users = sa.table(
        "users",
        sa.column("id", sa.Integer),
        sa.column("email", sa.String),
        sa.column("hashed_password", sa.String),
        sa.column("full_name", sa.String),
        sa.column("role", sa.String),
    )
    accounts = sa.table(
        "accounts",
        sa.column("id", sa.Integer),
        sa.column("user_id", sa.Integer),
        sa.column("balance", sa.Integer),
    )

    op.bulk_insert(
        users,
        [
            {
                "id": 1,
                "email": TEST_USER_EMAIL,
                "hashed_password": get_password_hash(TEST_USER_PASSWORD),
                "full_name": "Test User",
                "role": "user",
            },
            {
                "id": 2,
                "email": TEST_ADMIN_EMAIL,
                "hashed_password": get_password_hash(TEST_ADMIN_PASSWORD),
                "full_name": "Test Admin",
                "role": "admin",
            },
        ],
    )
    op.bulk_insert(
        accounts,
        [
            {"id": 1, "user_id": 1, "balance": 0},
        ],
    )

    # Сдвигаем sequence, чтобы автоинкремент не конфликтовал с явными id
    op.execute(
        "SELECT setval(pg_get_serial_sequence('users', 'id'), "
        "(SELECT MAX(id) FROM users))"
    )
    op.execute(
        "SELECT setval(pg_get_serial_sequence('accounts', 'id'), "
        "(SELECT MAX(id) FROM accounts))"
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.execute(
        "DELETE FROM accounts WHERE user_id IN "
        "(SELECT id FROM users WHERE email IN "
        f"('{TEST_USER_EMAIL}', '{TEST_ADMIN_EMAIL}'))"
    )
    op.execute(
        "DELETE FROM users WHERE email IN "
        f"('{TEST_USER_EMAIL}', '{TEST_ADMIN_EMAIL}')"
    )
