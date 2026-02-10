import uuid
from decimal import Decimal
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Wallet


async def get_wallet_by_id(
    db: AsyncSession,
    wallet_id: uuid.UUID,
    for_update: bool = False
) -> Optional[Wallet]:
    
    query = select(Wallet).where(Wallet.id == wallet_id)
    
    if for_update:
        query = query.with_for_update()
    
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def create_wallet(
    db: AsyncSession,
    initial_balance: Decimal = Decimal("0.00")
) -> Wallet:
    wallet = Wallet(balance=initial_balance)
    db.add(wallet)
    await db.flush()
    await db.refresh(wallet)
    return wallet


async def update_wallet_balance(
    db: AsyncSession,
    wallet: Wallet,
    new_balance: Decimal
) -> Wallet:
    wallet.balance = new_balance
    await db.flush()
    await db.refresh(wallet)
    return wallet
