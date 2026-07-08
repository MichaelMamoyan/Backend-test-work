from app.core.security import get_password_hash, verify_password, create_access_token
from app.models.user import User
from app.models.account import Account
from app.repositories.user import UserRepository
from app.repositories.account import AccountRepository


class UserService:
    def __init__(self, db):
        self.db = db
        self.user_repository = UserRepository(db)
        self.account_repository = AccountRepository(db)

    async def register(self, email: str, password: str, full_name: str):
        return await self.create_user(
            email=email,
            password=password,
            full_name=full_name,
            role="user",
        )

    async def login(self, email: str, password: str):
        user = await self.user_repository.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise ValueError("Invalid credentials")

        token = create_access_token({"sub": str(user.id)})
        return {"access_token": token, "token_type": "bearer"}

    async def get_user_accounts(self, user_id: int) -> list[Account]:
        """Получить все счета пользователя"""
        return await self.account_repository.list_by_user_id(user_id)

    # --- Администрирование пользователей ---

    async def create_user(
        self,
        email: str,
        password: str,
        full_name: str,
        role: str = "user",
    ) -> User:
        existing_user = await self.user_repository.get_by_email(email)
        if existing_user:
            raise ValueError("User with this email already exists")

        user = User(
            email=email,
            hashed_password=get_password_hash(password),
            full_name=full_name,
            role=role,
        )
        user = await self.user_repository.create(user)

        # Обычному пользователю сразу заводим счёт
        if role == "user":
            await self.account_repository.create(Account(user_id=user.id))

        return user

    async def update_user(
        self,
        user_id: int,
        email: str | None = None,
        password: str | None = None,
        full_name: str | None = None,
    ) -> User:
        user = await self.user_repository.get_by_id(user_id)
        if not user:
            raise ValueError("User not found")

        if email is not None and email != user.email:
            existing = await self.user_repository.get_by_email(email)
            if existing:
                raise ValueError("User with this email already exists")
            user.email = email

        if full_name is not None:
            user.full_name = full_name

        if password is not None:
            user.hashed_password = get_password_hash(password)

        return await self.user_repository.update(user)

    async def delete_user(self, user_id: int) -> None:
        user = await self.user_repository.get_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        await self.user_repository.delete(user)

    async def list_users(self) -> list[User]:
        return await self.user_repository.list_all()
