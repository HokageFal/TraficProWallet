from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models.order import Order, OrderStatus
from uuid import UUID
from typing import List

async def create_order(
    db: AsyncSession,
    user_id: int,
    items: list,
    total_price: float
) -> Order:
    order = Order(
        user_id=user_id,
        items=items,
        total_price=total_price
    )
    db.add(order)
    await db.commit()
    await db.refresh(order)
    return order

async def get_order_by_id(db: AsyncSession, order_id: UUID) -> Order | None:
    result = await db.execute(select(Order).where(Order.id == order_id))
    return result.scalar_one_or_none()

async def get_user_orders(db: AsyncSession, user_id: int) -> List[Order]:
    result = await db.execute(
        select(Order).where(Order.user_id == user_id).order_by(Order.created_at.desc())
    )
    return list(result.scalars().all())

async def update_order_status(
    db: AsyncSession,
    order_id: UUID,
    status: OrderStatus
) -> Order | None:
    order = await get_order_by_id(db, order_id)
    if order:
        order.status = status
        await db.commit()
        await db.refresh(order)
    return order
