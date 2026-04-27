from pydantic import BaseModel
from typing import List
from datetime import datetime
from .models import OrderStatus

class CartItem(BaseModel):
    product_id: str
    quantity: int

class CartOut(BaseModel):
    items: List[CartItem]

class OrderItemOut(BaseModel):
    product_id: str
    quantity: float
    price_at_buy: float

    class Config:
        from_attributes = True

class OrderOut(BaseModel):
    id: str
    total_amount: float
    status: OrderStatus
    created_at: datetime
    items: List[OrderItemOut]

    class Config:
        from_attributes = True
