import uuid
from decimal import Decimal
from typing import List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Transaction, TransactionType


async def create_transaction(
    db: AsyncSession,
    wallet_id: uuid.UUID,
    transaction_type: TransactionType,
    amount: Decimal
) -> Transaction:
    transaction = Transaction(
        wallet_id=wallet_id,
        type=transaction_type,
        amount=amount
    )
    db.add(transaction)
    await db.flush()
    await db.refresh(transaction)
    return transaction


async def get_wallet_transactions(
    db: AsyncSession,
    wallet_id: uuid.UUID,
    limit: int = 100
) -> List[Transaction]:
    query = (
        select(Transaction)
        .where(Transaction.wallet_id == wallet_id)
        .order_by(Transaction.created_at.desc())
        .limit(limit)
    )
    result = await db.execute(query)
    return list(result.scalars().all())
