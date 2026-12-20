"""Reseller API endpoints (RESELLER only).

Covers wallet, transactions, customers, orders, subscriptions, servers.
"""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.exceptions import InsufficientWalletBalanceError
from app.models.customer import Customer
from app.models.order import Order
from app.models.subscription import Subscription
from app.models.user import User
from app.models.wallet import Wallet
from app.services.customer_service import create_customer, get_customer, list_customers, update_customer
from app.services.order_service import create_reseller_order
from app.services.server_service import is_server_eligible, list_servers
from app.services.wallet_service import list_transactions

router = APIRouter()


class WalletResponse(BaseModel):
    balance: int


class CustomerCreateRequest(BaseModel):
    name: str
    phone: str | None = None
    email: str | None = None
    notes: str | None = None


class CustomerResponse(BaseModel):
    id: str
    name: str
    phone: str | None
    email: str | None
    notes: str | None


class OrderCreateRequest(BaseModel):
    customer_id: str
    plan_id: str
    server_id: str
    idempotency_key: str


class OrderResponse(BaseModel):
    id: str
    reseller_id: str
    customer_id: str
    plan_id: str
    server_id: str
    purchase_price: int
    currency: str
    quota: int | None
    duration_days: int | None
    status: str
    provider_reference: str | None
    idempotency_key: str
    created_at: str


def _require_reseller(user: User) -> None:
    if user.role != "RESELLER":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Reseller access required")


@router.get("/reseller/wallet")
def reseller_wallet(user: User = Depends(get_current_user), session: Session = Depends(get_db)) -> WalletResponse:
    _require_reseller(user)
    profile_id = user.reseller_profile.id if user.reseller_profile else None
    wallet = (
        session.query(Wallet).filter(Wallet.reseller_id == profile_id).one_or_none()
        if profile_id is not None
        else None
    )
    if wallet is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Wallet not found")
    return WalletResponse(balance=wallet.balance or 0)


@router.get("/reseller/wallet/transactions")
def reseller_wallet_transactions(user: User = Depends(get_current_user), session: Session = Depends(get_db)) -> list[dict]:
    _require_reseller(user)
    profile_id = user.reseller_profile.id if user.reseller_profile else None
    wallet = (
        session.query(Wallet).filter(Wallet.reseller_id == profile_id).one_or_none()
        if profile_id is not None
        else None
    )
    if wallet is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Wallet not found")
    transactions = list_transactions(session, wallet.id)
    return [
        {
            "id": str(transaction.id),
            "type": transaction.type,
            "amount": transaction.amount,
            "balance_after": transaction.balance_after,
            "actor_id": str(transaction.actor_id),
            "reference": transaction.reference,
            "description": transaction.description,
            "created_at": transaction.created_at.isoformat() if transaction.created_at else "",
        }
        for transaction in transactions
    ]


@router.post("/reseller/customers", response_model= CustomerResponse)
def reseller_create_customer(request: CustomerCreateRequest, user: User = Depends(get_current_user), session: Session = Depends(get_db)) -> CustomerResponse:
    _require_reseller(user)
    profile_id = user.reseller_profile.id if user.reseller_profile else None
    customer = create_customer(session=session, reseller_id=profile_id, name=request.name, phone=request.phone, email=request.email, notes=request.notes)
    return CustomerResponse(id=str(customer.id), name=customer.name, phone=customer.phone, email=customer.email, notes=customer.notes)


@router.get("/reseller/customers")
def reseller_list_customers(user: User = Depends(get_current_user), session: Session = Depends(get_db)) -> list[CustomerResponse]:
    _require_reseller(user)
    profile_id = user.reseller_profile.id if user.reseller_profile else None
    customers = list_customers(session, profile_id)
    return [CustomerResponse(id=str(customer.id), name=customer.name, phone=customer.phone, email=customer.email, notes=customer.notes) for customer in customers]


@router.patch("/reseller/customers/{customer_id}", response_model= CustomerResponse)
def reseller_update_customer(customer_id: str, request: CustomerCreateRequest, user: User = Depends(get_current_user), session: Session = Depends(get_db)) -> CustomerResponse:
    _require_reseller(user)
    profile_id = user.reseller_profile.id if user.reseller_profile else None
    customer = update_customer(session=session, customer_id=customer_id, reseller_id=profile_id, updates={"name": request.name, "phone": request.phone, "email": request.email, "notes": request.notes})
    if customer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    return CustomerResponse(id=str(customer.id), name=customer.name, phone=customer.phone, email=customer.email, notes=customer.notes)


@router.get("/reseller/customers/{customer_id}/subscriptions")
def reseller_customer_subscriptions(customer_id: str, user: User = Depends(get_current_user), session: Session = Depends(get_db)) -> list[dict]:
    _require_reseller(user)
    profile_id = user.reseller_profile.id if user.reseller_profile else None
    subscriptions = (
        session.query(Subscription)
        .filter(Subscription.customer_id == UUID(customer_id), Subscription.reseller_id == UUID(str(profile_id)))
        .order_by(Subscription.created_at.desc())
        .all()
    )
    return [
        {
            "id": str(subscription.id),
            "order_id": str(subscription.order_id),
            "status": subscription.status,
            "provider_reference": subscription.provider_reference,
            "starts_at": subscription.starts_at.isoformat() if subscription.starts_at else "",
            "expires_at": subscription.expires_at.isoformat() if subscription.expires_at else "",
        }
        for subscription in subscriptions
    ]


@router.post("/reseller/orders", response_model= OrderResponse)
def reseller_create_order(request: OrderCreateRequest, user: User = Depends(get_current_user), session: Session = Depends(get_db)) -> OrderResponse:
    _require_reseller(user)
    profile_id = user.reseller_profile.id if user.reseller_profile else None
    try:
        order = create_reseller_order(
            session=session,
            reseller_id=profile_id,
            customer_id=UUID(request.customer_id),
            plan_id=UUID(request.plan_id),
            server_id=UUID(request.server_id),
            idempotency_key=request.idempotency_key,
            actor_id=user.id,
        )
    except (InsufficientWalletBalanceError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    return OrderResponse(
        id=str(order.id),
        reseller_id=str(order.reseller_id),
        customer_id=str(order.customer_id),
        plan_id=str(order.plan_id),
        server_id=str(order.server_id),
        purchase_price=order.purchase_price,
        currency=order.currency,
        quota=order.quota,
        duration_days=order.duration_days,
        status=order.status,
        provider_reference=order.provider_reference,
        idempotency_key=order.idempotency_key,
        created_at=order.created_at.isoformat() if order.created_at else "",
    )


@router.get("/reseller/orders")
def reseller_list_orders(user: User = Depends(get_current_user), session: Session = Depends(get_db)) -> list[OrderResponse]:
    _require_reseller(user)
    profile_id = user.reseller_profile.id if user.reseller_profile else None
    orders = session.query(Order).filter(Order.reseller_id == UUID(str(profile_id))).order_by(Order.created_at.desc()).all()
    return [
        OrderResponse(
            id=str(order.id),
            reseller_id=str(order.reseller_id),
            customer_id=str(order.customer_id),
            plan_id=str(order.plan_id),
            server_id=str(order.server_id),
            purchase_price=order.purchase_price,
            currency=order.currency,
            quota=order.quota,
            duration_days=order.duration_days,
            status=order.status,
            provider_reference=order.provider_reference,
            idempotency_key=order.idempotency_key,
            created_at=order.created_at.isoformat() if order.created_at else "",
        )
        for order in orders
    ]


@router.get("/reseller/subscriptions")
def reseller_list_subscriptions(user: User = Depends(get_current_user), session: Session = Depends(get_db)) -> list[dict]:
    _require_reseller(user)
    profile_id = user.reseller_profile.id if user.reseller_profile else None
    subscriptions = session.query(Subscription).filter(Subscription.reseller_id == UUID(str(profile_id))).order_by(Subscription.created_at.desc()).all()
    return [
        {
            "id": str(subscription.id),
            "order_id": str(subscription.order_id),
            "status": subscription.status,
            "provider_reference": subscription.provider_reference,
            "starts_at": subscription.starts_at.isoformat() if subscription.starts_at else "",
            "expires_at": subscription.expires_at.isoformat() if subscription.expires_at else "",
        }
        for subscription in subscriptions
    ]


@router.get("/reseller/subscriptions/{subscription_id}")
def reseller_get_subscription(subscription_id: str, user: User = Depends(get_current_user), session: Session = Depends(get_db)) -> dict:
    _require_reseller(user)
    profile_id = user.reseller_profile.id if user.reseller_profile else None
    subscription = (
        session.query(Subscription)
        .filter(Subscription.id == UUID(subscription_id), Subscription.reseller_id == UUID(str(profile_id)))
        .one_or_none()
    )
    if subscription is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subscription not found")
    return {
        "id": str(subscription.id),
        "order_id": str(subscription.order_id),
        "status": subscription.status,
        "provider_reference": subscription.provider_reference,
        "starts_at": subscription.starts_at.isoformat() if subscription.starts_at else "",
        "expires_at": subscription.expires_at.isoformat() if subscription.expires_at else "",
    }


@router.get("/reseller/servers")
def list_reseller_servers(user: User = Depends(get_current_user), session: Session = Depends(get_db)) -> list[dict]:
    _require_reseller(user)
    servers = list_servers(session)
    eligible = [server for server in servers if is_server_eligible(server)]
    return [
        {
            "id": str(server.id),
            "name": server.name,
            "country_id": str(server.country_id),
            "hosting_provider_id": str(server.hosting_provider_id),
            "hostname": server.hostname,
            "public_ip": server.public_ip,
            "status": server.status,
            "capacity": server.capacity,
            "current_allocation": server.current_allocation,
            "health_status": server.health_status,
            "maintenance": server.maintenance,
        }
        for server in eligible
    ]
