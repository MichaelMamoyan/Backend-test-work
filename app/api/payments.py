from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.core.dependencies import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.payment import PaymentResponse
from app.services.payment import PaymentService

router = APIRouter(prefix="/users", tags=["Payments"])


@router.get("/me/payments", response_model=List[PaymentResponse])
async def get_my_payments(
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Получить список своих платежей
    """
    service = PaymentService(db)
    return await service.get_user_payments(
        user_id=current_user.id,
        limit=limit,
        offset=offset,
    )
