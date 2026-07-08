from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.payment import Payment


class PaymentRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_transaction_id(
        self,
        transaction_id: str,
    ):
        result = await self.db.execute(
            select(Payment).where(
                Payment.transaction_id == transaction_id
            )
        )
        return result.scalar_one_or_none()

    async def create(
        self,
        payment: Payment,
    ):
        self.db.add(payment)
        await self.db.commit()
        await self.db.refresh(payment)
        return payment