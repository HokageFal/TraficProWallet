from fastapi import FastAPI
from app.core.config import settings
from app.core.exceptions import InsufficientFundsError, WalletNotFoundError
from app.core.exception_handlers import (
    wallet_not_found_handler,
    insufficient_funds_handler
)
from app.api.endpoints import wallets

app = FastAPI(
    title=settings.APP_TITLE,
    version=settings.APP_VERSION
)

# Регистрация глобальных обработчиков исключений
app.add_exception_handler(WalletNotFoundError, wallet_not_found_handler)
app.add_exception_handler(InsufficientFundsError, insufficient_funds_handler)

# Подключение роутеров
app.include_router(wallets.router)


@app.get("/")
async def root():
    return {"message": "Wallet API"}


@app.get("/health")
async def health():
    return {"status": "ok"}
