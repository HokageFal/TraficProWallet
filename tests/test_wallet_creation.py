import uuid
from decimal import Decimal

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
class TestWalletCreation:

    async def test_create_wallet_success(self, client: AsyncClient):
        response = await client.post("/api/v1/wallets")

        assert response.status_code == 201
        data = response.json()

        assert "id" in data
        assert "balance" in data
        assert "updated_at" in data

        wallet_uuid = uuid.UUID(data["id"])
        assert isinstance(wallet_uuid, uuid.UUID)
        assert Decimal(data["balance"]) == Decimal("0.00")

    async def test_create_multiple_wallets(self, client: AsyncClient):
        wallet_ids = []

        for _ in range(3):
            response = await client.post("/api/v1/wallets")
            assert response.status_code == 201
            wallet_ids.append(response.json()["id"])

        assert len(wallet_ids) == len(set(wallet_ids))
