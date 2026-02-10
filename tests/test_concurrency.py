import asyncio
from decimal import Decimal

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Wallet, Transaction
from tests.conftest import WalletFixture


@pytest.mark.asyncio
class TestConcurrency:

    async def test_concurrent_withdrawals(
        self,
        client: AsyncClient,
        test_wallet_with_balance: WalletFixture,
        db_session: AsyncSession,
    ):
        wallet_id = test_wallet_with_balance.id
        withdraw_amount = "200.00"
        num_requests = 10

        async def make_withdraw_request():
            return await client.post(
                f"/api/v1/wallets/{wallet_id}/operation",
                json={"operationType": "WITHDRAW", "amount": withdraw_amount},
            )

        responses = await asyncio.gather(
            *[make_withdraw_request() for _ in range(num_requests)]
        )

        successful = [r for r in responses if hasattr(r, 'status_code') and r.status_code == 200]
        failed = [r for r in responses if hasattr(r, 'status_code') and r.status_code == 400]

        assert len(successful) == 5, f"Expected 5 successful, got {len(successful)}"
        assert len(failed) == 5, f"Expected 5 failed, got {len(failed)}"

        result = await db_session.get(Wallet, wallet_id)
        assert (
            result.balance == Decimal("0.00")
        ), f"Expected balance 0.00, got {result.balance}"

        result = await db_session.execute(
            select(Transaction).where(Transaction.wallet_id == wallet_id)
        )
        transactions = result.scalars().all()
        assert len(transactions) == 5, f"Expected 5 transactions, got {len(transactions)}"

    async def test_concurrent_mixed_operations(
        self,
        client: AsyncClient,
        test_wallet_with_balance: WalletFixture,
        db_session: AsyncSession,
    ):
        wallet_id = test_wallet_with_balance.id
        initial_balance = test_wallet_with_balance.balance

        async def deposit():
            return await client.post(
                f"/api/v1/wallets/{wallet_id}/operation",
                json={"operationType": "DEPOSIT", "amount": "100.00"},
            )

        async def withdraw():
            return await client.post(
                f"/api/v1/wallets/{wallet_id}/operation",
                json={"operationType": "WITHDRAW", "amount": "100.00"},
            )

        responses = await asyncio.gather(
            *[deposit() for _ in range(5)], *[withdraw() for _ in range(5)]
        )

        assert all(r.status_code == 200 for r in responses)

        result = await db_session.get(Wallet, wallet_id)
        assert result.balance == initial_balance

    async def test_concurrent_deposits(
        self, client: AsyncClient, test_wallet: WalletFixture, db_session: AsyncSession
    ):
        wallet_id = test_wallet.id
        num_deposits = 10
        deposit_amount = "50.00"

        async def make_deposit():
            return await client.post(
                f"/api/v1/wallets/{wallet_id}/operation",
                json={"operationType": "DEPOSIT", "amount": deposit_amount},
            )

        responses = await asyncio.gather(*[make_deposit() for _ in range(num_deposits)])

        assert all(r.status_code == 200 for r in responses)

        result = await db_session.get(Wallet, wallet_id)
        expected_balance = Decimal(deposit_amount) * num_deposits
        assert result.balance == expected_balance
