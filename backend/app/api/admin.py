from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_super_admin
from app.core.exceptions import InsufficientWalletBalanceError, InvalidWalletAmountError
from app.models.user import User
from app.models.wallet import Wallet
from app.services.reseller_service import create_reseller as create_reseller_service
from app.services.wallet_service import credit_wallet, debit_wallet, list_transactions
from app.services.plan_service import create_plan, list_plans, update_plan
from app.services.pricing_service import resolve_effective_price, set_reseller_plan_price
from app.models.plan import Plan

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
    wallet = session.get(Wallet, UUID(reseller_id))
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

    return WalletResponse(id=str(wallet.id), reseller_id=str(wallet.reseller_id), balance=wallet.balance)


@router.post("/admin/resellers/{reseller_id}/wallet/debit")
def debit_wallet_endpoint(
    reseller_id: str,
    request: WalletAmountRequest,
    admin: User = Depends(require_super_admin),
    session: Session = Depends(get_db),
) -> WalletResponse:
    wallet = session.get(Wallet, UUID(reseller_id))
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

    return WalletResponse(id=str(wallet.id), reseller_id=str(wallet.reseller_id), balance=wallet.balance)


@router.get("/admin/resellers/{reseller_id}/wallet/transactions")
def list_wallet_transactions(
    reseller_id: str,
    admin: User = Depends(require_super_admin),
    session: Session = Depends(get_db),
) -> list[WalletTransactionResponse]:
    wallet = session.get(Wallet, UUID(reseller_id))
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
