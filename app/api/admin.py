from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.core.dependencies import get_current_admin
from app.core.database import get_db
from app.models.user import User
from app.schemas.user import (
    AdminUserCreate,
    AdminUserUpdate,
    UserResponse,
    UserWithAccounts,
)
from app.services.user import UserService

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/me", response_model=UserResponse)
async def admin_me(
    current_admin: User = Depends(get_current_admin),
):
    """Данные администратора о себе (id, email, full_name, role)"""
    return current_admin


@router.get("/users", response_model=List[UserWithAccounts])
async def list_users(
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """Список пользователей с их счетами и балансами"""
    service = UserService(db)
    return await service.list_users()


@router.post(
    "/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_user(
    data: AdminUserCreate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """Создать пользователя"""
    service = UserService(db)
    try:
        return await service.create_user(
            email=data.email,
            password=data.password,
            full_name=data.full_name,
            role=data.role,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    data: AdminUserUpdate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """Обновить пользователя"""
    service = UserService(db)
    try:
        return await service.update_user(
            user_id=user_id,
            email=data.email,
            password=data.password,
            full_name=data.full_name,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """Удалить пользователя"""
    service = UserService(db)
    try:
        await service.delete_user(user_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
