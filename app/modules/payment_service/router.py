from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import get_db
from app.modules.auth_service.deps import get_current_user
from app.modules.auth_service.models import User
from app.modules.order_service.models import Order, OrderStatus
from .models import Payment
from .schemas import PaymentSimulate, PaymentOut

router = APIRouter(prefix="/payments", tags=["Payments (Mock)"])

@router.post("/simulate", response_model=PaymentOut)
async def simulate_payment(sim_in: PaymentSimulate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Order).where(Order.id == sim_in.order_id))
    order = result.scalars().first()
    
    if not order or order.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Order not found")
        
    if order.status != OrderStatus.PENDING:
        raise HTTPException(status_code=400, detail="Order is not pending")
    
    # Create Payment Record
    payment = Payment(
        order_id=order.id,
        status="success",
        payment_method=sim_in.payment_method,
        gross_amount=order.total_amount
    )
    db.add(payment)
    
    # Update Order Status
    order.status = OrderStatus.PAID
    
    await db.commit()
    await db.refresh(payment)
    
    return payment
