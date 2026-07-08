import hashlib
import hmac
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.account import Account
from app.models.payment import Payment
from app.repositories.account import AccountRepository
from app.repositories.payment import PaymentRepository
from app.repositories.user import UserRepository
from app.schemas.webhook import WebhookRequest, WebhookResponse

class WebhookService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.account_repo = AccountRepository(db)
        self.payment_repo = PaymentRepository(db)
        self.user_repo = UserRepository(db)
    
    def verify_signature(self, data: WebhookRequest) -> bool:
        """
        Проверяет подпись SHA256.

        Строка формируется как конкатенация значений в алфавитном порядке
        ключей + секретный ключ: {account_id}{amount}{transaction_id}{user_id}{secret_key}
        """
        values = {
            "account_id": str(data.account_id),
            "amount": str(data.amount),
            "transaction_id": data.transaction_id,
            "user_id": str(data.user_id),
        }
        concat_str = "".join(values[key] for key in sorted(values)) + settings.SECRET_KEY
        computed = hashlib.sha256(concat_str.encode()).hexdigest()
        return hmac.compare_digest(computed, data.signature)
    
    async def process_payment(self, data: WebhookRequest) -> WebhookResponse:
        # 1. Проверяем подпись
        if not self.verify_signature(data):
            raise ValueError("Invalid signature")
        
        # 2. Проверяем пользователя
        user = await self.user_repo.get_by_id(data.user_id)
        if not user:
            raise ValueError(f"User with id {data.user_id} not found")
        
        # 3. Проверяем уникальность транзакции
        existing = await self.payment_repo.get_by_transaction_id(data.transaction_id)
        if existing:
            raise ValueError(f"Transaction {data.transaction_id} already processed")
        
        # 4. Находим или создаем счет
        account = await self.account_repo.get_by_id(data.account_id)
        if not account:
            account = Account(
                id=data.account_id,
                user_id=data.user_id,
                balance=0
            )
            await self.account_repo.create(account)
        else:
            if account.user_id != data.user_id:
                raise ValueError("Account does not belong to this user")
        
        # 5. Создаем платеж
        payment = Payment(
            account_id=account.id,
            transaction_id=data.transaction_id,
            amount=data.amount
        )
        await self.payment_repo.create(payment)
        
        # 6. Начисляем средства
        account.balance += data.amount
        await self.account_repo.save(account)
        
        return WebhookResponse(
            status="success",
            transaction_id=data.transaction_id,
            balance=account.balance,
            message="Payment processed successfully"
        )