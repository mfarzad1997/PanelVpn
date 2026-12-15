"""Public plans endpoint for authenticated users.

Returns active plans with resolved effective price for the caller.
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.plan import Plan
from app.services.pricing_service import resolve_effective_price
from app.models.user import User

router = APIRouter()


class AvailablePlanResponse(BaseModel):
    plan_id: str
    name: str
    data_quota_gb: int | None
    duration_days: int | None
    price: int | None
    source: str | None
    enabled: bool


@router.get("/plans", response_model=list[AvailablePlanResponse])
def list_available_plans(user: User = Depends(get_current_user), session: Session = Depends(get_db)) -> list[AvailablePlanResponse]:
    profile_id = None
    if user.role == "RESELLER":
        profile_id = user.reseller_profile.id if user.reseller_profile else None

    plans = session.query(Plan).order_by(Plan.name.asc()).all()
    result: list[AvailablePlanResponse] = []

    for plan in plans:
        if not plan.is_active:
            continue
        effective = resolve_effective_price(session, reseller_id=profile_id, plan_id=plan.id) if profile_id else {
            "plan_found": True,
            "plan_active": True,
            "enabled": False,
            "price": None,
            "source": None,
        }
        if not effective.get("enabled"):
            continue
        result.append(
            AvailablePlanResponse(
                plan_id=str(plan.id),
                name=plan.name,
                data_quota_gb=plan.data_quota_gb,
                duration_days=plan.duration_days,
                price=effective.get("price"),
                source=effective.get("source"),
                enabled=True,
            )
        )

    return result
