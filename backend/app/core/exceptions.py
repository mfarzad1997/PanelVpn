"""Expected business-rule errors raised by wallet/order services."""


class PanelVpnError(Exception):
    """Base error for expected business rule violations."""


class InsufficientWalletBalanceError(PanelVpnError):
    """Raised when a debit exceeds the available wallet balance."""


class InvalidWalletAmountError(PanelVpnError):
    """Raised when a wallet operation amount is not a positive integer."""
