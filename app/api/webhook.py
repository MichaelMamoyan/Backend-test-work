from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.webhook import WebhookRequest, WebhookResponse
from app.services.webhook import WebhookService

router = APIRouter(prefix="/webhook", tags=["Webhook"])

@router.post("/payment", response_model=WebhookResponse)
async def handle_payment(
    data: WebhookRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Обработка вебхука от платежной системы
    
    Проверяет подпись, создает транзакцию и начисляет средства на счет
    """
    service = WebhookService(db)
    try:
        result = await service.process_payment(data)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))