from decimal import Decimal

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Wallet, Transaction, TransactionType
from tests.conftest import WalletFixture


@pytest.mark.asyncio
class TestDeposit:

    async def test_deposit_success(
        self, client: AsyncClient, test_wallet: WalletFixture, db_session: AsyncSession
    ):
        deposit_amount = "500.50"

        response = await client.post(
            f"/api/v1/wallets/{test_wallet.id}/operation",
            json={"operationType": "DEPOSIT", "amount": deposit_amount},
        )

        assert response.status_code == 200
        data = response.json()

        assert "wallet" in data
        assert "transaction" in data
        assert Decimal(data["wallet"]["balance"]) == Decimal(deposit_amount)
        assert data["transaction"]["type"] == "DEPOSIT"
        assert Decimal(data["transaction"]["amount"]) == Decimal(deposit_amount)

        result = await db_session.get(Wallet, test_wallet.id)
        assert result.balance == Decimal(deposit_amount)

    async def test_multiple_deposits(
        self, client: AsyncClient, test_wallet: WalletFixture, db_session: AsyncSession
    ):
        amounts = ["100.00", "200.50", "50.25"]
        expected_balance = Decimal("0.00")

        for amount in amounts:
            response = await client.post(
                f"/api/v1/wallets/{test_wallet.id}/operation",
                json={"operationType": "DEPOSIT", "amount": amount},
            )
            assert response.status_code == 200
            expected_balance += Decimal(amount)

        result = await db_session.get(Wallet, test_wallet.id)
        assert result.balance == expected_balance

    async def test_deposit_creates_transaction(
        self, client: AsyncClient, test_wallet: WalletFixture, db_session: AsyncSession
    ):
        response = await client.post(
            f"/api/v1/wallets/{test_wallet.id}/operation",
            json={"operationType": "DEPOSIT", "amount": "100.00"},
        )

        assert response.status_code == 200

        result = await db_session.execute(
            select(Transaction).where(Transaction.wallet_id == test_wallet.id)
        )
        transactions = result.scalars().all()

        assert len(transactions) == 1
        assert transactions[0].type == TransactionType.DEPOSIT
        assert transactions[0].amount == Decimal("100.00")
