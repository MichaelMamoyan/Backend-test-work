from sqlalchemy import delete, select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.account import Account
from app.models.payment import Payment
from app.models.user import User


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_email(self, email: str):
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()

    async def get_by_id(self, user_id: int):
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def list_all(self) -> list[User]:
        result = await self.db.execute(
            select(User)
            .options(selectinload(User.accounts))
            .order_by(User.id)
        )
        return list(result.scalars().all())

    async def create(self, user: User):
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def update(self, user: User):
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def delete(self, user: User):
        # Каскадно удаляем зависимые платежи и счета, затем самого пользователя
        account_ids = select(Account.id).where(Account.user_id == user.id)
        await self.db.execute(
            delete(Payment).where(Payment.account_id.in_(account_ids))
        )
        await self.db.execute(
            delete(Account).where(Account.user_id == user.id)
        )
        await self.db.delete(user)
        await self.db.commit()
