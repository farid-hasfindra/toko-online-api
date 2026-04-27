from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
import json

from app.core.database import get_db
from app.core.redis import get_redis
from app.modules.auth_service.deps import get_current_admin
from .models import Product, Category
from .schemas import ProductCreate, ProductOut, CategoryCreate, CategoryOut
import redis.asyncio as redis

router = APIRouter(prefix="/products", tags=["Products"])

@router.post("/categories", response_model=CategoryOut, dependencies=[Depends(get_current_admin)])
async def create_category(category_in: CategoryCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Category).where(Category.name == category_in.name))
    if result.scalars().first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category already exists")
    
    category = Category(name=category_in.name)
    db.add(category)
    await db.commit()
    await db.refresh(category)
    return category

@router.post("/", response_model=ProductOut, dependencies=[Depends(get_current_admin)])
async def create_product(product_in: ProductCreate, db: AsyncSession = Depends(get_db), redis_client: redis.Redis = Depends(get_redis)):
    # Check category
    result = await db.execute(select(Category).where(Category.id == product_in.category_id))
    if not result.scalars().first():
        raise HTTPException(status_code=404, detail="Category not found")
        
    product = Product(**product_in.model_dump())
    db.add(product)
    await db.commit()
    await db.refresh(product)
    
    # Invalidate cache
    await redis_client.delete("cache:products_list")
    
    return product

@router.get("/", response_model=list[ProductOut])
async def list_products(db: AsyncSession = Depends(get_db), redis_client: redis.Redis = Depends(get_redis)):
    # 1. Try to get from Redis Cache
    cached_products = await redis_client.get("cache:products_list")
    if cached_products:
        return json.loads(cached_products)
        
    # 2. If not in cache, fetch from DB
    result = await db.execute(select(Product).options(selectinload(Product.category)))
    products = result.scalars().all()
    
    # Parse to dict using Pydantic to prepare for JSON serialization
    products_data = [ProductOut.model_validate(p).model_dump(mode="json") for p in products]
    
    # 3. Save to Cache for 5 minutes
    await redis_client.setex("cache:products_list", 300, json.dumps(products_data))
    
    return products_data

@router.get("/{product_id}", response_model=ProductOut)
async def get_product(product_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product).options(selectinload(Product.category)).where(Product.id == product_id))
    product = result.scalars().first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product
