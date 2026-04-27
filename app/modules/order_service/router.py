from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
import json

from app.core.database import get_db
from app.core.redis import get_redis
from app.modules.auth_service.deps import get_current_user
from app.modules.auth_service.models import User
from app.modules.product_service.models import Product
from .models import Order, OrderItem, OrderStatus
from .schemas import CartItem, CartOut, OrderOut
import redis.asyncio as redis

router = APIRouter(prefix="/orders", tags=["Orders"])

# --- Cart in Redis ---
def cart_key(user_id: str) -> str:
    return f"cart:{user_id}"

@router.post("/cart", response_model=CartOut)
async def add_to_cart(cart_item: CartItem, current_user: User = Depends(get_current_user), redis_client: redis.Redis = Depends(get_redis), db: AsyncSession = Depends(get_db)):
    # Check if product exists and stock available
    result = await db.execute(select(Product).where(Product.id == cart_item.product_id))
    product = result.scalars().first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
        
    if product.stock < cart_item.quantity:
        raise HTTPException(status_code=400, detail="Not enough stock available")
        
    key = cart_key(current_user.id)
    await redis_client.hset(key, cart_item.product_id, str(cart_item.quantity))
    
    # Return current cart
    cart_data = await redis_client.hgetall(key)
    items = [{"product_id": k, "quantity": int(v)} for k, v in cart_data.items()]
    return CartOut(items=items)

@router.get("/cart", response_model=CartOut)
async def get_cart(current_user: User = Depends(get_current_user), redis_client: redis.Redis = Depends(get_redis)):
    key = cart_key(current_user.id)
    cart_data = await redis_client.hgetall(key)
    items = [{"product_id": k, "quantity": int(v)} for k, v in cart_data.items()]
    return CartOut(items=items)

# --- Checkout ---
@router.post("/checkout", response_model=OrderOut)
async def checkout(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db), redis_client: redis.Redis = Depends(get_redis)):
    key = cart_key(current_user.id)
    cart_data = await redis_client.hgetall(key)
    
    if not cart_data:
        raise HTTPException(status_code=400, detail="Cart is empty")

    order = Order(user_id=current_user.id, total_amount=0)
    db.add(order)
    
    total_amount = 0.0
    for product_id, qty_str in cart_data.items():
        qty = int(qty_str)
        result = await db.execute(select(Product).where(Product.id == product_id))
        product = result.scalars().first()
        
        if not product or product.stock < qty:
            raise HTTPException(status_code=400, detail=f"Product {product_id} is out of stock or insufficient")
            
        product.stock -= qty # Decrease stock immediately
        total_amount += product.price * qty
        
        order_item = OrderItem(order=order, product_id=product_id, quantity=qty, price_at_buy=product.price)
        db.add(order_item)
        
    order.total_amount = total_amount
    await db.commit()
    await db.refresh(order)
    
    # Clear cart
    await redis_client.delete(key)
    await redis_client.delete("cache:products_list") # invalidate product list cache since stock changed
    
    # Fetch result with items for response
    result_order = await db.execute(select(Order).options(selectinload(Order.items)).where(Order.id == order.id))
    return result_order.scalars().first()

@router.get("/{order_id}", response_model=OrderOut)
async def get_order(order_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Order).options(selectinload(Order.items)).where(Order.id == order_id))
    order = result.scalars().first()
    if not order or order.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Order not found")
    return order
