import uuid
from decimal import Decimal

import pytest
from httpx import AsyncClient

from app.db.models import Wallet
from tests.conftest import WalletFixture


@pytest.mark.asyncio
class TestWalletBalance:

    async def test_get_wallet_success(self, client: AsyncClient, test_wallet: WalletFixture):
        response = await client.get(f"/api/v1/wallets/{test_wallet.id}")

        assert response.status_code == 200
        data = response.json()

        assert data["id"] == str(test_wallet.id)
        assert Decimal(data["balance"]) == test_wallet.balance
        assert "updated_at" in data

    async def test_get_wallet_not_found(self, client: AsyncClient):
        non_existent_uuid = uuid.uuid4()
        response = await client.get(f"/api/v1/wallets/{non_existent_uuid}")

        assert response.status_code == 404
        data = response.json()

        assert "detail" in data
        assert "wallet_id" in data
        assert data["wallet_id"] == str(non_existent_uuid)

    async def test_get_wallet_invalid_uuid(self, client: AsyncClient):
        response = await client.get("/api/v1/wallets/invalid-uuid")
        assert response.status_code == 422
