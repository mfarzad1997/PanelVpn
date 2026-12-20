"""Admin API endpoints (SUPER_ADMIN only).

Covers resellers, wallet credit/debit/transactions, plans, reseller-specific
pricing, orders, countries, hosting providers, servers, server groups.
"""

from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_super_admin
from app.api.reseller import OrderResponse
from app.core.exceptions import InsufficientWalletBalanceError, InvalidWalletAmountError
from app.models.country import Country
from app.models.customer import Customer
from app.models.hosting_provider import HostingProvider
from app.models.order import Order
from app.models.plan import Plan, ServerGroup
from app.models.reseller_profile import ResellerProfile
from app.models.server import Server
from app.models.subscription import Subscription
from app.models.user import User
from app.models.wallet import Wallet
from app.services.reseller_service import create_reseller as create_reseller_service
from app.services.wallet_service import credit_wallet, debit_wallet, list_transactions
from app.services.plan_service import create_plan, list_plans, update_plan
from app.services.pricing_service import resolve_effective_price, set_reseller_plan_price
from app.services.country_service import create_country, list_countries
from app.services.hosting_provider_service import create_provider, list_providers
from app.services.server_service import create_server, list_servers, update_server
from app.services.audit_service import list_audit_logs
from app.services.audit_service import log_action

router = APIRouter()


@router.get("/admin/overview")
def admin_overview(admin: User = Depends(require_super_admin)) -> dict:
    return {
        "service": "panelvpn-admin",
        "admin": {"id": str(admin.id), "email": admin.email, "role": admin.role},
    }


class CreateResellerRequest(BaseModel):
    email: str
    password: str
    company_name: str


class ResellerResponse(BaseModel):
    id: str
    email: str
    company_name: str
    role: str


@router.post("/admin/resellers", response_model= ResellerResponse)
def create_reseller(
    request: CreateResellerRequest,
    admin: User = Depends(require_super_admin),
    session: Session = Depends(get_db),
) -> ResellerResponse:
    existing = session.query(User).filter(User.email == request.email).first()
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Reseller email already exists")

    profile = create_reseller_service(session=session, email=request.email, password=request.password, company_name=request.company_name)
    return ResellerResponse(id=str(profile.id), email=request.email, company_name=request.company_name, role="RESELLER")


class WalletResponse(BaseModel):
    id: str
    reseller_id: str
    balance: int


class WalletTransactionResponse(BaseModel):
    id: str
    type: str
    amount: int
    balance_after: int
    actor_id: str
    reference: str
    description: str
    created_at: str


class WalletAmountRequest(BaseModel):
    amount: int
    description: str | None = None


@router.post("/admin/resellers/{reseller_id}/wallet/credit")
def credit_wallet_endpoint(
    reseller_id: str,
    request: WalletAmountRequest,
    admin: User = Depends(require_super_admin),
    session: Session = Depends(get_db),
) -> WalletResponse:
    wallet = session.query(Wallet).filter(Wallet.reseller_id == UUID(reseller_id)).one_or_none()
    if wallet is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Wallet not found")

    try:
        transaction = credit_wallet(
            session=session,
            wallet=wallet,
            amount=request.amount,
            actor_id=admin.id,
            reference=f"admin-credit-{uuid4()}",
            description=request.description or "Admin credit",
        )
    except InvalidWalletAmountError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    except InsufficientWalletBalanceError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    log_action(session, action="WALLET_CREDIT", target_entity="wallet", target_id=str(wallet.reseller_id), actor_id=admin.id, metadata=f"amount={transaction.amount}")

    return WalletResponse(id=str(wallet.id), reseller_id=str(wallet.reseller_id), balance=wallet.balance)


@router.post("/admin/resellers/{reseller_id}/wallet/debit")
def debit_wallet_endpoint(
    reseller_id: str,
    request: WalletAmountRequest,
    admin: User = Depends(require_super_admin),
    session: Session = Depends(get_db),
) -> WalletResponse:
    wallet = session.query(Wallet).filter(Wallet.reseller_id == UUID(reseller_id)).one_or_none()
    if wallet is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Wallet not found")

    try:
        transaction = debit_wallet(
            session=session,
            wallet=wallet,
            amount=request.amount,
            actor_id=admin.id,
            reference=f"admin-debit-{uuid4()}",
            description=request.description or "Admin debit",
        )
    except InvalidWalletAmountError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    except InsufficientWalletBalanceError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    log_action(session, action="WALLET_DEBIT", target_entity="wallet", target_id=str(wallet.reseller_id), actor_id=admin.id, metadata=f"amount={transaction.amount}")

    return WalletResponse(id=str(wallet.id), reseller_id=str(wallet.reseller_id), balance=wallet.balance)


@router.get("/admin/resellers/{reseller_id}/wallet/transactions")
def list_wallet_transactions(
    reseller_id: str,
    admin: User = Depends(require_super_admin),
    session: Session = Depends(get_db),
) -> list[WalletTransactionResponse]:
    wallet = session.query(Wallet).filter(Wallet.reseller_id == UUID(reseller_id)).one_or_none()
    if wallet is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Wallet not found")

    transactions = list_transactions(session, wallet.id)
    return [
        WalletTransactionResponse(
            id=str(transaction.id),
            type=transaction.type,
            amount=transaction.amount,
            balance_after=transaction.balance_after,
            actor_id=str(transaction.actor_id),
            reference=transaction.reference,
            description=transaction.description,
            created_at=transaction.created_at.isoformat() if transaction.created_at else "",
        )
        for transaction in transactions
    ]


class PlanResponse(BaseModel):
    id: str
    name: str
    description: str
    data_quota_gb: int | None
    duration_days: int | None
    default_purchase_price: int
    fallback_pricing_enabled: bool
    is_active: bool


class PlanCreateRequest(BaseModel):
    name: str
    description: str = ""
    data_quota_gb: int | None = None
    duration_days: int | None = None
    default_purchase_price: int
    fallback_pricing_enabled: bool = True
    is_active: bool = True


class PlanUpdateRequest(BaseModel):
    name: str | None = None
    description: str | None = None
    data_quota_gb: int | None = None
    duration_days: int | None = None
    default_purchase_price: int | None = None
    fallback_pricing_enabled: bool | None = None
    is_active: bool | None = None


@router.post("/admin/plans", response_model= PlanResponse)
def create_plan_endpoint(request: PlanCreateRequest, admin: User = Depends(require_super_admin), session: Session = Depends(get_db)) -> PlanResponse:
    plan = create_plan(
        session=session,
        name=request.name,
        description=request.description,
        data_quota_gb=request.data_quota_gb,
        duration_days=request.duration_days,
        default_purchase_price=request.default_purchase_price,
        fallback_pricing_enabled=request.fallback_pricing_enabled,
        is_active=request.is_active,
    )
    return PlanResponse(
        id=str(plan.id),
        name=plan.name,
        description=plan.description,
        data_quota_gb=plan.data_quota_gb,
        duration_days=plan.duration_days,
        default_purchase_price=plan.default_purchase_price,
        fallback_pricing_enabled=plan.fallback_pricing_enabled,
        is_active=plan.is_active,
    )


@router.get("/admin/plans")
def list_plan_endpoints(admin: User = Depends(require_super_admin), session: Session = Depends(get_db)) -> list[PlanResponse]:
    plans = list_plans(session)
    return [
        PlanResponse(
            id=str(plan.id),
            name=plan.name,
            description=plan.description,
            data_quota_gb=plan.data_quota_gb,
            duration_days=plan.duration_days,
            default_purchase_price=plan.default_purchase_price,
            fallback_pricing_enabled=plan.fallback_pricing_enabled,
            is_active=plan.is_active,
        )
        for plan in plans
    ]


@router.patch("/admin/plans/{plan_id}", response_model= PlanResponse)
def update_plan_endpoint(plan_id: str, request: PlanUpdateRequest, admin: User = Depends(require_super_admin), session: Session = Depends(get_db)) -> PlanResponse:
    plan = session.get(Plan, UUID(plan_id))
    if plan is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found")

    updates = {}
    if request.name is not None:
        updates["name"] = request.name
    if request.description is not None:
        updates["description"] = request.description
    if request.data_quota_gb is not None:
        updates["data_quota_gb"] = request.data_quota_gb
    if request.duration_days is not None:
        updates["duration_days"] = request.duration_days
    if request.default_purchase_price is not None:
        updates["default_purchase_price"] = request.default_purchase_price
    if request.fallback_pricing_enabled is not None:
        updates["fallback_pricing_enabled"] = request.fallback_pricing_enabled
    if request.is_active is not None:
        updates["is_active"] = request.is_active

    updated = update_plan(session=session, plan_id=plan.id, updates=updates)
    return PlanResponse(
        id=str(updated.id),
        name=updated.name,
        description=updated.description,
        data_quota_gb=updated.data_quota_gb,
        duration_days=updated.duration_days,
        default_purchase_price=updated.default_purchase_price,
        fallback_pricing_enabled=updated.fallback_pricing_enabled,
        is_active=updated.is_active,
    )


@router.put("/admin/resellers/{reseller_id}/pricing/{plan_id}")
def set_reseller_plan_price_endpoint(
    reseller_id: str,
    plan_id: str,
    request: dict,
    admin: User = Depends(require_super_admin),
    session: Session = Depends(get_db),
) -> dict:
    reseller_uuid = UUID(reseller_id)
    plan_uuid = UUID(plan_id)
    if session.get(Plan, plan_uuid) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found")

    override = set_reseller_plan_price(
        session=session,
        reseller_id=reseller_uuid,
        plan_id=plan_uuid,
        price=request.get("price", 0),
        is_active=request.get("is_active", True),
    )
    return {
        "reseller_id": str(override.reseller_id),
        "plan_id": str(override.plan_id),
        "price": override.price,
        "is_active": override.is_active,
    }


@router.get("/admin/orders")
def list_orders(admin: User = Depends(require_super_admin), session: Session = Depends(get_db)) -> list[dict]:
    orders = session.query(Order).order_by(Order.created_at.desc()).all()
    result = []
    for order in orders:
        reseller = session.get(ResellerProfile, order.reseller_id)
        customer = session.get(Customer, order.customer_id)
        plan = session.get(Plan, order.plan_id)
        server = session.get(Server, order.server_id)
        result.append(
            {
                "id": str(order.id),
                "reseller_id": str(order.reseller_id),
                "customer_id": str(order.customer_id),
                "plan_id": str(order.plan_id),
                "server_id": str(order.server_id),
                "purchase_price": order.purchase_price,
                "currency": order.currency,
                "quota": order.quota,
                "duration_days": order.duration_days,
                "status": order.status,
                "provider_reference": order.provider_reference,
                "idempotency_key": order.idempotency_key,
                "created_at": order.created_at.isoformat() if order.created_at else "",
                "reseller_company": reseller.company_name if reseller else None,
                "customer_name": customer.name if customer else None,
                "plan_name": plan.name if plan else None,
                "server_name": server.name if server else None,
            }
        )
    return result


class CountryResponse(BaseModel):
    id: str
    name: str
    code: str


@router.post("/admin/countries", response_model= CountryResponse)
def create_country_endpoint(
    request: dict,
    admin: User = Depends(require_super_admin),
    session: Session = Depends(get_db),
) -> CountryResponse:
    country = create_country(session=session, name=request.get("name", ""), code=request.get("code", ""))
    return CountryResponse(id=str(country.id), name=country.name, code=country.code)


@router.get("/admin/countries")
def list_country_endpoints(admin: User = Depends(require_super_admin), session: Session = Depends(get_db)) -> list[CountryResponse]:
    countries = list_countries(session)
    return [CountryResponse(id=str(country.id), name=country.name, code=country.code) for country in countries]


class HostingProviderResponse(BaseModel):
    id: str
    name: str
    description: str


@router.post("/admin/providers", response_model= HostingProviderResponse)
def create_provider_endpoint(
    request: dict,
    admin: User = Depends(require_super_admin),
    session: Session = Depends(get_db),
) -> HostingProviderResponse:
    provider = create_provider(session=session, name=request.get("name", ""), description=request.get("description", ""))
    return HostingProviderResponse(id=str(provider.id), name=provider.name, description=provider.description)


@router.get("/admin/providers")
def list_provider_endpoints(admin: User = Depends(require_super_admin), session: Session = Depends(get_db)) -> list[HostingProviderResponse]:
    providers = list_providers(session)
    return [HostingProviderResponse(id=str(provider.id), name=provider.name, description=provider.description) for provider in providers]


class ServerCreateRequest(BaseModel):
    name: str
    country_id: str
    hosting_provider_id: str
    hostname: str
    public_ip: str | None = None
    status: str = "ACTIVE"
    capacity: int = 0
    current_allocation: int = 0
    health_status: str = "HEALTHY"
    maintenance: bool = False


class ServerResponse(BaseModel):
    id: str
    name: str
    country_id: str
    hosting_provider_id: str
    hostname: str
    public_ip: str | None
    status: str
    capacity: int
    current_allocation: int
    health_status: str
    maintenance: bool


@router.post("/admin/servers", response_model= ServerResponse)
def create_server_endpoint(
    request: ServerCreateRequest,
    admin: User = Depends(require_super_admin),
    session: Session = Depends(get_db),
) -> ServerResponse:
    server = create_server(
        session=session,
        name=request.name,
        country_id=UUID(request.country_id),
        hosting_provider_id=UUID(request.hosting_provider_id),
        hostname=request.hostname,
        public_ip=request.public_ip,
        status=request.status,
        capacity=request.capacity,
        current_allocation=request.current_allocation,
        health_status=request.health_status,
        maintenance=request.maintenance,
    )
    return ServerResponse(
        id=str(server.id),
        name=server.name,
        country_id=str(server.country_id),
        hosting_provider_id=str(server.hosting_provider_id),
        hostname=server.hostname,
        public_ip=server.public_ip,
        status=server.status,
        capacity=server.capacity,
        current_allocation=server.current_allocation,
        health_status=server.health_status,
        maintenance=server.maintenance,
    )


@router.get("/admin/servers")
def list_server_endpoints(admin: User = Depends(require_super_admin), session: Session = Depends(get_db)) -> list[ServerResponse]:
    servers = list_servers(session)
    return [
        ServerResponse(
            id=str(server.id),
            name=server.name,
            country_id=str(server.country_id),
            hosting_provider_id=str(server.hosting_provider_id),
            hostname=server.hostname,
            public_ip=server.public_ip,
            status=server.status,
            capacity=server.capacity,
            current_allocation=server.current_allocation,
            health_status=server.health_status,
            maintenance=server.maintenance,
        )
        for server in servers
    ]


class ServerUpdateRequest(BaseModel):
    status: str | None = None
    health_status: str | None = None
    maintenance: bool | None = None
    capacity: int | None = None
    current_allocation: int | None = None


@router.patch("/admin/servers/{server_id}", response_model= ServerResponse)
def update_server_endpoint(
    server_id: str,
    request: ServerUpdateRequest,
    admin: User = Depends(require_super_admin),
    session: Session = Depends(get_db),
) -> ServerResponse:
    server = update_server(session=session, server_id=server_id, updates=request.model_dump(exclude_none=True))
    return ServerResponse(
        id=str(server.id),
        name=server.name,
        country_id=str(server.country_id),
        hosting_provider_id=str(server.hosting_provider_id),
        hostname=server.hostname,
        public_ip=server.public_ip,
        status=server.status,
        capacity=server.capacity,
        current_allocation=server.current_allocation,
        health_status=server.health_status,
        maintenance=server.maintenance,
    )


class ServerGroupCreateRequest(BaseModel):
    name: str
    country: str = "Unknown"


@router.post("/admin/server-groups")
def create_server_group_endpoint(
    request: ServerGroupCreateRequest,
    admin: User = Depends(require_super_admin),
    session: Session = Depends(get_db),
) -> dict:
    group = ServerGroup(name=request.name, country=request.country)
    session.add(group)
    session.commit()
    session.refresh(group)
    return {"id": str(group.id), "name": group.name, "country": group.country}


@router.get("/admin/resellers")
def list_resellers(admin: User = Depends(require_super_admin), session: Session = Depends(get_db)) -> list[dict]:
    profiles = session.query(ResellerProfile).order_by(ResellerProfile.created_at.desc()).all()
    wallets = {wallet.reseller_id: wallet for wallet in session.query(Wallet).all()}
    result = []
    for profile in profiles:
        wallet = wallets.get(profile.id)
        user = session.get(User, profile.user_id)
        result.append(
            {
                "reseller_id": str(profile.id),
                "user_id": str(profile.user_id),
                "company_name": profile.company_name,
                "email": user.email if user else None,
                "balance": (wallet.balance or 0) if wallet else 0,
                "status": user.role if user else None,
            }
        )
    return result


class AuditLogResponse(BaseModel):
    id: str
    actor_id: str | None
    action: str
    target_entity: str
    target_id: str | None
    safe_metadata: str | None
    correlation_id: str | None
    created_at: str


@router.get("/admin/audit-logs", summary="List audit logs")
def list_admin_audit_logs(admin: User = Depends(require_super_admin), session: Session = Depends(get_db)) -> list[AuditLogResponse]:
    """List recent immutable audit log entries (super admin only)."""
    logs = list_audit_logs(session)
    return [
        AuditLogResponse(
            id=str(log.id),
            actor_id=str(log.actor_id) if log.actor_id else None,
            action=log.action,
            target_entity=log.target_entity,
            target_id=log.target_id,
            safe_metadata=log.safe_metadata,
            correlation_id=log.correlation_id,
            created_at=log.created_at.isoformat() if log.created_at else "",
        )
        for log in logs
    ]
