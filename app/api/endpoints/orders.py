from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from redis.asyncio import Redis
from uuid import UUID
from slowapi import Limiter
from slowapi.util import get_remote_address
from app.db.base import get_db
from app.core.redis import get_redis
from app.core.security import get_current_user
from app.db.models.user import User
from app.schemas.order import OrderCreate, OrderResponse, OrderUpdate
from app.services import order_service
from app.queue.producer import send_new_order_event
from typing import List

router = APIRouter()
limiter = Limiter(key_func=get_remote_address)

@router.post("/orders/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("20/minute")
async def create_order(
    request: Request,
    order_data: OrderCreate,
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
    current_user: User = Depends(get_current_user)
):
    order = await order_service.create_order(
        db=db,
        redis=redis,
        user_id=current_user.id,
        items=order_data.items,
        total_price=order_data.total_price
    )
    
    await send_new_order_event({
        "order_id": str(order.id),
        "user_id": order.user_id,
        "total_price": order.total_price
    })
    
    return order

@router.get("/orders/", response_model=List[OrderResponse])
@limiter.limit("30/minute")
async def get_user_orders(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    orders = await order_service.get_user_orders(db, current_user.id)
    return orders

@router.get("/orders/{order_id}/", response_model=OrderResponse)
@limiter.limit("30/minute")
async def get_order(
    request: Request,
    order_id: UUID,
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
    current_user: User = Depends(get_current_user)
):
    order = await order_service.get_order(db, redis, order_id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    order_user_id = order.user_id if hasattr(order, 'user_id') else order.get('user_id')
    if order_user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this order"
        )
    
    return order

@router.patch("/orders/{order_id}/", response_model=OrderResponse)
@limiter.limit("20/minute")
async def update_order(
    request: Request,
    order_id: UUID,
    order_update: OrderUpdate,
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
    current_user: User = Depends(get_current_user)
):
    existing_order = await order_service.get_order(db, redis, order_id)
    
    if not existing_order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    order_user_id = existing_order.user_id if hasattr(existing_order, 'user_id') else existing_order.get('user_id')
    if order_user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this order"
        )
    
    updated_order = await order_service.update_order_status(
        db, redis, order_id, order_update.status
    )
    return updated_order
