from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.core.dependencies import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.account import AccountResponse
from app.schemas.user import UserResponse
from app.services.user import UserService

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: User = Depends(get_current_user),
):
    """
    Получить данные о себе (id, email, full_name, role)
    """
    return current_user

@router.get("/me/accounts", response_model=List[AccountResponse])
async def get_my_accounts(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Получить список своих счетов и балансов
    """
    service = UserService(db)
    return await service.get_user_accounts(current_user.id)