import hashlib

from app.core.config import settings


def make_signature(
    account_id: int,
    amount: int,
    transaction_id: str,
    user_id: int,
) -> str:
    """Считает подпись вебхука так же, как это делает сервис."""
    values = {
        "account_id": str(account_id),
        "amount": str(amount),
        "transaction_id": transaction_id,
        "user_id": str(user_id),
    }
    concat = "".join(values[key] for key in sorted(values)) + settings.SECRET_KEY
    return hashlib.sha256(concat.encode()).hexdigest()
