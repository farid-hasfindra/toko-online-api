from pydantic import BaseModel
from datetime import datetime

class PaymentSimulate(BaseModel):
    order_id: str
    payment_method: str

class PaymentOut(BaseModel):
    id: str
    order_id: str
    status: str
    payment_method: str
    gross_amount: float
    created_at: datetime

    class Config:
        from_attributes = True
