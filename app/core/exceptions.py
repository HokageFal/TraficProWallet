class WalletNotFoundError(Exception):
    def __init__(self, wallet_id: str):
        self.wallet_id = wallet_id
        super().__init__(f"Wallet with id {wallet_id} not found")


class InsufficientFundsError(Exception):
    def __init__(self, wallet_id: str, required: float, available: float):
        self.wallet_id = wallet_id
        self.required = required
        self.available = available
        super().__init__(
            f"Insufficient funds in wallet {wallet_id}. "
            f"Required: {required}, Available: {available}"
        )
