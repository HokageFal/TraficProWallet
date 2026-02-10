import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.db.models import TransactionType


class WalletOperationRequest(BaseModel):
    operationType: TransactionType = Field(..., description="Тип операции: DEPOSIT или WITHDRAW")
    amount: Decimal = Field(..., gt=0, description="Сумма операции (должна быть больше 0)")

    @field_validator("amount")
    @classmethod
    def validate_amount_precision(cls, v: Decimal) -> Decimal:
        if v.as_tuple().exponent < -2:
            raise ValueError("Amount must have at most 2 decimal places")
        return v


class WalletResponse(BaseModel):
    id: uuid.UUID
    balance: Decimal
    updated_at: datetime

    model_config = {"from_attributes": True}


class TransactionResponse(BaseModel):
    id: int
    wallet_id: uuid.UUID
    type: TransactionType
    amount: Decimal
    created_at: datetime

    model_config = {"from_attributes": True}


class WalletOperationResponse(BaseModel):
    wallet: WalletResponse
    transaction: TransactionResponse
