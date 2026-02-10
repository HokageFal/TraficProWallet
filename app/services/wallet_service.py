import uuid
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import InsufficientFundsError, WalletNotFoundError
from app.db.cruds import (
    get_wallet_by_id,
    update_wallet_balance,
    create_transaction,
    create_wallet
)
from app.db.models import TransactionType, Wallet, Transaction


class WalletService:
    @staticmethod
    async def create_wallet(db: AsyncSession) -> Wallet:
        async with db.begin():
            wallet = await create_wallet(db)
            return wallet

    @staticmethod
    async def get_balance(
        db: AsyncSession,
        wallet_uuid: uuid.UUID
    ) -> Wallet:
        wallet = await get_wallet_by_id(db, wallet_uuid, for_update=False)
        
        if not wallet:
            raise WalletNotFoundError(str(wallet_uuid))
        
        return wallet

    @staticmethod
    async def handle_operation(
        db: AsyncSession,
        wallet_uuid: uuid.UUID,
        operation_type: TransactionType,
        amount: Decimal
    ) -> tuple[Wallet, Transaction]:
        async with db.begin():
            wallet = await get_wallet_by_id(db, wallet_uuid, for_update=True)
            
            if not wallet:
                raise WalletNotFoundError(str(wallet_uuid))
            
            if operation_type == TransactionType.DEPOSIT:
                new_balance = wallet.balance + amount
            elif operation_type == TransactionType.WITHDRAW:
                if wallet.balance < amount:
                    raise InsufficientFundsError(
                        wallet_id=str(wallet_uuid),
                        required=float(amount),
                        available=float(wallet.balance)
                    )
                new_balance = wallet.balance - amount
            else:
                raise ValueError(f"Unknown operation type: {operation_type}")
            
            wallet = await update_wallet_balance(db, wallet, new_balance)
            
            transaction = await create_transaction(
                db=db,
                wallet_id=wallet_uuid,
                transaction_type=operation_type,
                amount=amount
            )
            
            return wallet, transaction
