from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CategoryBase(BaseModel):
    name: str

class CategoryCreate(CategoryBase):
    pass

class CategoryOut(CategoryBase):
    id: str

    class Config:
        from_attributes = True

class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    stock: int
    category_id: str

class ProductCreate(ProductBase):
    pass

class ProductOut(ProductBase):
    id: str
    created_at: datetime
    category: Optional[CategoryOut] = None

    class Config:
        from_attributes = True
