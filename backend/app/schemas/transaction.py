from pydantic import BaseModel


class TransactionOut(BaseModel):
    id: int
    txn_date: str
    description: str
    amount: float
    merchant: str | None = None
    category: str | None = None
    confidence: float | None = None
    source: str

    class Config:
        from_attributes = True
