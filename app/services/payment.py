from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.models.payment import Payment
from app.repositories.account import AccountRepository
from app.repositories.payment import PaymentRepository
from app.schemas.payment import PaymentResponse


class PaymentService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.account_repository = AccountRepository(db)
        self.payment_repository = PaymentRepository(db)

    async def get_user_payments(
        self,
        user_id: int,
        limit: int = 50,
        offset: int = 0,
    ) -> list[PaymentResponse]:
        accounts = await self.account_repository.list_by_user_id(user_id)
        if not accounts:
            return []

        account_ids = [a.id for a in accounts]
        stmt = (
            select(Payment)
            .where(Payment.account_id.in_(account_ids))
            .order_by(desc(Payment.created_at))
            .limit(limit)
            .offset(offset)
        )
        result = await self.db.execute(stmt)
        payments = result.scalars().all()

        return [PaymentResponse.model_validate(p) for p in payments]
