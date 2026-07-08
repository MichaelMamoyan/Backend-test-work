from pydantic import BaseModel


class AccountResponse(BaseModel):
    id: int
    balance: int

    class Config:
        from_attributes = True