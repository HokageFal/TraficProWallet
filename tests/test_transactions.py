from decimal import Decimal

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Wallet, Transaction, TransactionType
from tests.conftest import WalletFixture


@pytest.mark.asyncio
class TestTransactionHistory:

    async def test_transaction_order(
        self, client: AsyncClient, test_wallet: WalletFixture, db_session: AsyncSession
    ):
        await client.post(
            f"/api/v1/wallets/{test_wallet.id}/operation",
            json={"operationType": "DEPOSIT", "amount": "100.00"},
        )
        await client.post(
            f"/api/v1/wallets/{test_wallet.id}/operation",
            json={"operationType": "DEPOSIT", "amount": "200.00"},
        )
        await client.post(
            f"/api/v1/wallets/{test_wallet.id}/operation",
            json={"operationType": "WITHDRAW", "amount": "50.00"},
        )

        result = await db_session.execute(
            select(Transaction)
            .where(Transaction.wallet_id == test_wallet.id)
            .order_by(Transaction.created_at)
        )
        transactions = result.scalars().all()

        assert len(transactions) == 3
        assert transactions[0].type == TransactionType.DEPOSIT
        assert transactions[0].amount == Decimal("100.00")
        assert transactions[1].type == TransactionType.DEPOSIT
        assert transactions[1].amount == Decimal("200.00")
        assert transactions[2].type == TransactionType.WITHDRAW
        assert transactions[2].amount == Decimal("50.00")
