import asyncio
import uuid
from decimal import Decimal
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

from main import app
from app.core.config import settings
from app.db.models import Base, Wallet
from app.db.database import get_db

TEST_DATABASE_URL = settings.DATABASE_URL.replace("app_db", "test_db").replace(
    "postgresql://", "postgresql+asyncpg://"
)

test_engine = create_async_engine(TEST_DATABASE_URL, echo=False, poolclass=NullPool)
TestSessionLocal = async_sessionmaker(
    test_engine, class_=AsyncSession, expire_on_commit=False
)


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with TestSessionLocal() as session:
        yield session


@pytest_asyncio.fixture(scope="function")
async def client() -> AsyncGenerator[AsyncClient, None]:
    async def override_get_db():
        async with TestSessionLocal() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


class WalletFixture:
    def __init__(self, wallet_id: uuid.UUID, balance: Decimal):
        self.id = wallet_id
        self.balance = balance


@pytest_asyncio.fixture(scope="function")
async def test_wallet(db_session: AsyncSession) -> WalletFixture:
    async with db_session.begin():
        wallet = Wallet(balance=Decimal("0.00"))
        db_session.add(wallet)
        await db_session.flush()
        wallet_id = wallet.id
        balance = wallet.balance
    
    await db_session.commit()
    return WalletFixture(wallet_id, balance)


@pytest_asyncio.fixture(scope="function")
async def test_wallet_with_balance(db_session: AsyncSession) -> WalletFixture:
    async with db_session.begin():
        wallet = Wallet(balance=Decimal("1000.00"))
        db_session.add(wallet)
        await db_session.flush()
        wallet_id = wallet.id
        balance = wallet.balance
    
    await db_session.commit()
    return WalletFixture(wallet_id, balance)
