"""Reseller order flow: idempotency, wallet reservation/deduction, FakeProvider provisioning, refund.

Never trusts prices from the frontend; the applicable reseller price is always
calculated server-side via ``resolve_effective_price``.
"""

from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import InsufficientWalletBalanceError
from app.models.customer import Customer
from app.models.order import Order
from app.models.plan import Plan
from app.models.server import Server
from app.models.subscription import Subscription
from app.models.wallet import Wallet
from app.providers.fake_provider import FakeProvider
from app.providers.provider import Provider
from app.services.pricing_service import resolve_effective_price
from app.services.wallet_service import debit_wallet, refund_wallet
from app.services.server_service import is_server_eligible


default_provider: Provider = FakeProvider()


def create_reseller_order(
    session: Session,
    reseller_id,
    customer_id,
    plan_id,
    server_id,
    idempotency_key: str,
    actor_id,
    provider: Provider | None = None,
    quota: int | None = None,
    duration_days: int | None = None,
) -> Order:
    """Create and provision a reseller order.

    Steps:
      1. Return existing order if ``idempotency_key`` already used.
      2. Validate plan/server/customer/wallet exist.
      3. Resolve effective reseller price (never trust frontend price).
      4. Check wallet balance; reject if insufficient.
      5. Create PENDING order, debit wallet atomically.
      6. Call provider; on success mark COMPLETED + create Subscription.
      7. On provider failure, refund wallet and mark FAILED.
    """
    existing = session.query(Order).filter(Order.idempotency_key == idempotency_key).first()
    if existing is not None:
        return existing

    plan = session.get(Plan, UUID(str(plan_id)))
    server = session.get(Server, UUID(str(server_id)))
    customer = session.get(Customer, UUID(str(customer_id)))
    wallet = session.query(Wallet).filter(Wallet.reseller_id == UUID(str(reseller_id))).one_or_none()

    if plan is None or server is None or customer is None or wallet is None:
        raise ValueError("Order references an invalid entity")
    if customer.reseller_id != UUID(str(reseller_id)):
        raise ValueError("Customer does not belong to reseller")
    if not is_server_eligible(server):
        raise ValueError("Server is not eligible for new subscriptions")

    effective = resolve_effective_price(session=session, reseller_id=reseller_id, plan_id=plan_id)
    if not effective.get("enabled"):
        raise ValueError("Plan is not available for purchase")

    price = effective.get("price")
    if wallet.balance is None or wallet.balance < price:
        raise InsufficientWalletBalanceError("INSUFFICIENT_WALLET_BALANCE")

    order = Order(
        reseller_id=reseller_id,
        customer_id=customer_id,
        plan_id=plan_id,
        server_id=server_id,
        purchase_price=price,
        currency="IRR",
        quota=quota if quota is not None else plan.data_quota_gb,
        duration_days=duration_days if duration_days is not None else plan.duration_days,
        status="PENDING",
        idempotency_key=idempotency_key,
    )
    session.add(order)
    session.commit()
    order_id = order.id

    debit_wallet(
        session=session,
        wallet=wallet,
        amount=price,
        actor_id=actor_id,
        reference=f"order-{order_id}",
        description=f"Subscription purchase for order {order_id}",
    )

    provider_instance = provider if provider is not None else default_provider
    result = provider_instance.provision(
        plan_id=plan_id,
        server_id=server_id,
        idempotency_key=idempotency_key,
        duration_days=order.duration_days or 0,
    )

    if result.success:
        order.status = "COMPLETED"
        order.provider_reference = result.provider_reference
        subscription = Subscription(
            order_id=order.id,
            reseller_id=reseller_id,
            customer_id=customer_id,
            server_id=server_id,
            status="ACTIVE",
            provider_reference=result.provider_reference,
            starts_at=datetime.now(timezone.utc),
            expires_at=datetime.now(timezone.utc) + timedelta(days=order.duration_days or 0),
        )
        server.current_allocation = (server.current_allocation or 0) + 1
        session.add(subscription)
        session.commit()
        return order

    order.status = "FAILED"
    refund_wallet(
        session=session,
        wallet=wallet,
        amount=price,
        actor_id=actor_id,
        reference=f"refund-{order_id}",
        description=f"Refund for failed order {order_id}",
    )
    return order
