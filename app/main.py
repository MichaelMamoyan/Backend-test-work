import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy import text

from app.core.database import engine
from app.api import (
    auth_router,
    users_router,
    payments_router,
    webhook_router,
    admin_router
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting application...")
    async with engine.begin() as connection:
        await connection.execute(text("SELECT 1"))
    logger.info("Successfully connected to PostgreSQL")
    yield
    logger.info("Shutting down application...")

app = FastAPI(
    title="Backend Test API",
    version="1.0.0",
    lifespan=lifespan,
)

# Подключаем роуты
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(payments_router)
app.include_router(webhook_router)
app.include_router(admin_router)

@app.get("/")
async def root():
    return {
        "message": "Backend Test API is running!",
        "docs": "/docs"
    }