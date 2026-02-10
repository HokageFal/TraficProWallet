from fastapi import Request, status
from fastapi.responses import JSONResponse

from app.core.exceptions import InsufficientFundsError, WalletNotFoundError


async def wallet_not_found_handler(request: Request, exc: WalletNotFoundError) -> JSONResponse:

    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={
            "detail": str(exc),
            "wallet_id": exc.wallet_id
        }
    )


async def insufficient_funds_handler(request: Request, exc: InsufficientFundsError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "detail": str(exc),
            "wallet_id": exc.wallet_id,
            "required": exc.required,
            "available": exc.available
        }
    )
