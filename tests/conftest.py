"""Фикстуры для тестов.

Тесты работают на in-memory SQLite (по одному свежему движку на тест),
поэтому не требуют запущенного PostgreSQL. Зависимость get_db подменяется
на тестовую сессию.
"""
import os

# Значения окружения задаём ДО импорта app.core.config, чтобы Settings
# успешно инициализировался без реального .env (например, в CI).
os.environ.update(
    {
        "POSTGRES_USER": "test",
        "POSTGRES_PASSWORD": "test",
        "POSTGRES_DB": "test",
        "DB_HOST": "localhost",
        "DB_PORT": "5432",
        "DB_NAME": "test",
        "DB_USER": "test",
        "DB_PASSWORD": "test",
        "SECRET_KEY": "test_secret_key",
        "ALGORITHM": "HS256",
        "ACCESS_TOKEN_EXPIRE_MINUTES": "30",
        "DEBUG": "false",
    }
)

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.core.database import get_db
from app.core.security import get_password_hash
from app.main import app
from app.models.account import Account
from app.models.base import Base
from app.models.payment import Payment  # noqa: F401 — регистрируем таблицу
from app.models.user import User

TEST_DATABASE_URL = "sqlite+aiosqlite://"


@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session

    await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def user_token(client):
    """Регистрирует обычного пользователя и возвращает (token, user_id)."""
    await client.post(
        "/auth/register",
        json={
            "email": "user@test.com",
            "password": "user123",
            "full_name": "Test User",
        },
    )
    resp = await client.post(
        "/auth/login",
        json={"email": "user@test.com", "password": "user123"},
    )
    token = resp.json()["access_token"]
    me = await client.get("/users/me", headers={"Authorization": f"Bearer {token}"})
    return token, me.json()["id"]


@pytest_asyncio.fixture
async def admin_token(client, db_session):
    """Создаёт администратора напрямую в БД и возвращает его токен."""
    admin = User(
        email="admin@test.com",
        hashed_password=get_password_hash("admin123"),
        full_name="Test Admin",
        role="admin",
    )
    db_session.add(admin)
    await db_session.commit()

    resp = await client.post(
        "/auth/login",
        json={"email": "admin@test.com", "password": "admin123"},
    )
    return resp.json()["access_token"]
