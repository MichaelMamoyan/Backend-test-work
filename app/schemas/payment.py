from pydantic import BaseModel
from datetime import datetime


class PaymentResponse(BaseModel):
    id: int
    transaction_id: str
    account_id: int
    amount: int
    created_at: datetime

    class Config:
        from_attributes = True