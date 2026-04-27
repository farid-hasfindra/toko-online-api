from sqlalchemy import Column, String, Float, ForeignKey, DateTime, func
from app.core.database import Base
from uuid import uuid4

class Payment(Base):
    __tablename__ = "payments"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    order_id = Column(String, ForeignKey("orders.id"), nullable=False, unique=True)
    status = Column(String, default="pending") 
    payment_method = Column(String, nullable=True)
    gross_amount = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
