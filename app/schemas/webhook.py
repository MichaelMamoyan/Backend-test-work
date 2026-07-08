from pydantic import BaseModel, Field

class WebhookRequest(BaseModel):
    transaction_id: str = Field(..., description="Уникальный ID транзакции в сторонней системе")
    account_id: int = Field(..., description="ID счета пользователя")
    user_id: int = Field(..., description="ID пользователя")
    amount: int = Field(..., description="Сумма пополнения")
    signature: str = Field(..., description="Подпись SHA256")

    class Config:
        json_schema_extra = {
            "example": {
                "transaction_id": "5eae174f-7cd0-472c-bd36-35660f00132b",
                "user_id": 1,
                "account_id": 1,
                "amount": 100,
                "signature": "7b47e41efe564a062029da3367bde8844bea0fb049f894687cee5d57f2858bc8"
            }
        }

class WebhookResponse(BaseModel):
    status: str
    transaction_id: str
    balance: int
    message: str = ""