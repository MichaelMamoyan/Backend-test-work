from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.account import Account


class AccountRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(
        self,
        account_id: int,
    ):
        result = await self.db.execute(
            select(Account).where(Account.id == account_id)
        )
        return result.scalar_one_or_none()

    async def list_by_user_id(
        self,
        user_id: int,
    ) -> list[Account]:
        result = await self.db.execute(
            select(Account)
            .where(Account.user_id == user_id)
            .order_by(Account.id)
        )
        return list(result.scalars().all())

    async def create(
        self,
        account: Account,
    ):
        self.db.add(account)
        await self.db.commit()
        await self.db.refresh(account)
        return account

    async def save(
        self,
        account: Account,
    ):
        await self.db.commit()
        await self.db.refresh(account)
        return account
