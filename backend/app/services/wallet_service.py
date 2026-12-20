"""Wallet ledger operations (credit / debit / refund / list transactions).

All operations are atomic, append-only, and use integer minor units (IRR/toman).
Balance is a cache; ``wallet_transactions`` is the immutable source of truth.
"""

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.exceptions import InsufficientWalletBalanceError, InvalidWalletAmountError
from app.models.wallet import Wallet
from app.models.wallet_transaction import WalletTransaction


def credit_wallet(
    session: Session,
    wallet: Wallet,
    amount: int,
    actor_id,
    reference: str,
    description: str = "Admin credit",
) -> WalletTransaction:
    """Credit ``amount`` to ``wallet`` and append a CREDIT ledger entry."""
    wallet = session.query(Wallet).filter(Wallet.id == wallet.id).with_for_update().one()
    if amount <= 0:
        raise InvalidWalletAmountError("Wallet amount must be greater than zero")

    new_balance = (wallet.balance or 0) + amount
    wallet.balance = new_balance
    wallet.updated_at = datetime.now(timezone.utc)

    transaction = WalletTransaction(
        wallet_id=wallet.id,
        type="CREDIT",
        amount=amount,
        balance_after=new_balance,
        actor_id=actor_id,
        reference=reference,
        description=description,
    )
    session.add(transaction)
    session.commit()
    return transaction


def debit_wallet(
    session: Session,
    wallet: Wallet,
    amount: int,
    actor_id,
    reference: str,
    description: str = "Admin debit",
) -> WalletTransaction:
    """Debit ``amount`` from ``wallet`` and append a DEBIT ledger entry.

    Raises ``InsufficientWalletBalanceError`` if balance is insufficient.
    """
    wallet = session.query(Wallet).filter(Wallet.id == wallet.id).with_for_update().one()
    if amount <= 0:
        raise InvalidWalletAmountError("Wallet amount must be greater than zero")

    current_balance = wallet.balance or 0
    if current_balance < amount:
        raise InsufficientWalletBalanceError("INSUFFICIENT_WALLET_BALANCE")

    new_balance = current_balance - amount
    wallet.balance = new_balance
    wallet.updated_at = datetime.now(timezone.utc)

    transaction = WalletTransaction(
        wallet_id=wallet.id,
        type="DEBIT",
        amount=amount,
        balance_after=new_balance,
        actor_id=actor_id,
        reference=reference,
        description=description,
    )
    session.add(transaction)
    session.commit()
    return transaction


def refund_wallet(
    session: Session,
    wallet: Wallet,
    amount: int,
    actor_id,
    reference: str,
    description: str = "Purchase refund",
) -> WalletTransaction:
    """Refund ``amount`` to ``wallet`` and append a REFUND ledger entry."""
    wallet = session.query(Wallet).filter(Wallet.id == wallet.id).with_for_update().one()
    if amount <= 0:
        raise InvalidWalletAmountError("Wallet amount must be greater than zero")

    new_balance = (wallet.balance or 0) + amount
    wallet.balance = new_balance
    wallet.updated_at = datetime.now(timezone.utc)

    transaction = WalletTransaction(
        wallet_id=wallet.id,
        type="REFUND",
        amount=amount,
        balance_after=new_balance,
        actor_id=actor_id,
        reference=reference,
        description=description,
    )
    session.add(transaction)
    session.commit()
    return transaction


def list_transactions(session: Session, wallet_id) -> list[WalletTransaction]:
    """Return all wallet transactions for ``wallet_id``, newest first."""
    from uuid import UUID

    return (
        session.query(WalletTransaction)
        .filter(WalletTransaction.wallet_id == UUID(str(wallet_id)))
        .order_by(WalletTransaction.created_at.desc())
        .all()
    )
