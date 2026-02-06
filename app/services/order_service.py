import json
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from redis.asyncio import Redis
from app.db.cruds.order import (
    create_order as db_create_order,
    get_order_by_id as db_get_order,
    get_user_orders as db_get_user_orders,
    update_order_status as db_update_order_status
)
from app.db.models.order import Order, OrderStatus
from typing import List

CACHE_TTL = 300

async def create_order(
    db: AsyncSession,
    redis: Redis,
    user_id: int,
    items: list,
    total_price: float
) -> Order:
    order = await db_create_order(db, user_id, items, total_price)
    
    cache_key = f"order:{order.id}"
    order_data = {
        "id": str(order.id),
        "user_id": order.user_id,
        "items": order.items,
        "total_price": order.total_price,
        "status": order.status.value,
        "created_at": order.created_at.isoformat()
    }
    await redis.setex(cache_key, CACHE_TTL, json.dumps(order_data))
    
    return order

async def get_order(
    db: AsyncSession,
    redis: Redis,
    order_id: UUID
) -> Order | None:
    cache_key = f"order:{order_id}"
    
    cached_data = await redis.get(cache_key)
    if cached_data:
        return json.loads(cached_data)
    
    order = await db_get_order(db, order_id)
    if order:
        order_data = {
            "id": str(order.id),
            "user_id": order.user_id,
            "items": order.items,
            "total_price": order.total_price,
            "status": order.status.value,
            "created_at": order.created_at.isoformat()
        }
        await redis.setex(cache_key, CACHE_TTL, json.dumps(order_data))
    
    return order

async def get_user_orders(
    db: AsyncSession,
    user_id: int
) -> List[Order]:
    return await db_get_user_orders(db, user_id)

async def update_order_status(
    db: AsyncSession,
    redis: Redis,
    order_id: UUID,
    status: OrderStatus
) -> Order | None:
    order = await db_update_order_status(db, order_id, status)
    
    if order:
        cache_key = f"order:{order_id}"
        await redis.delete(cache_key)
        
        order_data = {
            "id": str(order.id),
            "user_id": order.user_id,
            "items": order.items,
            "total_price": order.total_price,
            "status": order.status.value,
            "created_at": order.created_at.isoformat()
        }
        await redis.setex(cache_key, CACHE_TTL, json.dumps(order_data))
    
    return order
