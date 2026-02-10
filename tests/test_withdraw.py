from decimal import Decimal

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Wallet
from tests.conftest import WalletFixture


@pytest.mark.asyncio
class TestWithdraw:

    async def test_withdraw_success(
        self,
        client: AsyncClient,
        test_wallet_with_balance: WalletFixture,
        db_session: AsyncSession,
    ):
        withdraw_amount = "300.00"
        initial_balance = test_wallet_with_balance.balance

        response = await client.post(
            f"/api/v1/wallets/{test_wallet_with_balance.id}/operation",
            json={"operationType": "WITHDRAW", "amount": withdraw_amount},
        )

        assert response.status_code == 200
        data = response.json()

        expected_balance = initial_balance - Decimal(withdraw_amount)
        assert Decimal(data["wallet"]["balance"]) == expected_balance
        assert data["transaction"]["type"] == "WITHDRAW"
        assert Decimal(data["transaction"]["amount"]) == Decimal(withdraw_amount)

    async def test_withdraw_insufficient_funds(
        self, client: AsyncClient, test_wallet: WalletFixture
    ):
        response = await client.post(
            f"/api/v1/wallets/{test_wallet.id}/operation",
            json={"operationType": "WITHDRAW", "amount": "100.00"},
        )

        assert response.status_code == 400
        data = response.json()

        assert "detail" in data
        assert "wallet_id" in data
        assert "required" in data
        assert "available" in data
        assert data["required"] == 100.0
        assert data["available"] == 0.0

    async def test_withdraw_exact_balance(
        self,
        client: AsyncClient,
        test_wallet_with_balance: WalletFixture,
        db_session: AsyncSession,
    ):
        balance = str(test_wallet_with_balance.balance)

        response = await client.post(
            f"/api/v1/wallets/{test_wallet_with_balance.id}/operation",
            json={"operationType": "WITHDRAW", "amount": balance},
        )

        assert response.status_code == 200
        data = response.json()

        assert Decimal(data["wallet"]["balance"]) == Decimal("0.00")

        result = await db_session.get(Wallet, test_wallet_with_balance.id)
        assert result.balance == Decimal("0.00")
