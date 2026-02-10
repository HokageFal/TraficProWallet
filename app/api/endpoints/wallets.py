import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.schemas import (
    WalletOperationRequest,
    WalletResponse,
    WalletOperationResponse
)
from app.services import WalletService

router = APIRouter(prefix="/api/v1/wallets", tags=["wallets"])


@router.post(
    "",
    response_model=WalletResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать новый кошелек"
)
async def create_wallet(db: AsyncSession = Depends(get_db)):
    """
    Создать новый кошелек с нулевым балансом
    
    Возвращает UUID созданного кошелька и начальный баланс
    """
    wallet = await WalletService.create_wallet(db)
    return WalletResponse.model_validate(wallet)


@router.get(
    "/{wallet_uuid}",
    response_model=WalletResponse,
    status_code=status.HTTP_200_OK,
    summary="Получить информацию о кошельке"
)
async def get_wallet(
    wallet_uuid: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    wallet = await WalletService.get_balance(db, wallet_uuid)
    return WalletResponse.model_validate(wallet)


@router.post(
    "/{wallet_uuid}/operation",
    response_model=WalletOperationResponse,
    status_code=status.HTTP_200_OK,
    summary="Выполнить операцию с кошельком"
)
async def wallet_operation(
    wallet_uuid: uuid.UUID,
    operation: WalletOperationRequest,
    db: AsyncSession = Depends(get_db)
):
    wallet, transaction = await WalletService.handle_operation(
        db=db,
        wallet_uuid=wallet_uuid,
        operation_type=operation.operationType,
        amount=operation.amount
    )
    
    return WalletOperationResponse(
        wallet=WalletResponse.model_validate(wallet),
        transaction=transaction
    )
