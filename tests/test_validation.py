import pytest
from httpx import AsyncClient

from app.db.models import Wallet
from tests.conftest import WalletFixture


@pytest.mark.asyncio
class TestValidation:

    @pytest.mark.parametrize(
        "amount,expected_status",
        [
            ("-100.00", 422),
            ("0.00", 422),
            ("100.123", 422),
        ],
    )
    async def test_invalid_amount(
        self, client: AsyncClient, test_wallet: WalletFixture, amount: str, expected_status: int
    ):
        response = await client.post(
            f"/api/v1/wallets/{test_wallet.id}/operation",
            json={"operationType": "DEPOSIT", "amount": amount},
        )

        assert response.status_code == expected_status

    async def test_invalid_operation_type(
        self, client: AsyncClient, test_wallet: WalletFixture
    ):
        response = await client.post(
            f"/api/v1/wallets/{test_wallet.id}/operation",
            json={"operationType": "INVALID", "amount": "100.00"},
        )

        assert response.status_code == 422

    async def test_missing_fields(self, client: AsyncClient, test_wallet: WalletFixture):
        response = await client.post(
            f"/api/v1/wallets/{test_wallet.id}/operation",
            json={"amount": "100.00"},
        )
        assert response.status_code == 422

        response = await client.post(
            f"/api/v1/wallets/{test_wallet.id}/operation",
            json={"operationType": "DEPOSIT"},
        )
        assert response.status_code == 422
