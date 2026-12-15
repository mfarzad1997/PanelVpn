"""Reseller-specific pricing resolution and overrides.

Price precedence:
  1. Active reseller-plan override (RESELLER source)
  2. Plan default price when fallback enabled (BASE source)
  3. Disabled otherwise
"""

from uuid import UUID

from sqlalchemy.orm import Session

from app.models.plan import Plan
from app.models.reseller_plan_price import ResellerPlanPrice


def get_reseller_plan_price(session: Session, reseller_id, plan_id) -> ResellerPlanPrice | None:
    """Return the reseller-specific price override for ``plan_id``, if any."""
    return (
        session.query(ResellerPlanPrice)
        .filter(
            ResellerPlanPrice.reseller_id == UUID(str(reseller_id)),
            ResellerPlanPrice.plan_id == UUID(str(plan_id)),
        )
        .one_or_none()
    )


def set_reseller_plan_price(session: Session, reseller_id, plan_id, price: int, is_active: bool = True) -> ResellerPlanPrice:
    """Create or update a reseller-specific price override for a plan."""
    override = get_reseller_plan_price(session, reseller_id, plan_id)
    if override is None:
        override = ResellerPlanPrice(reseller_id=reseller_id, plan_id=plan_id, price=price, is_active=is_active)
        session.add(override)
    else:
        override.price = price
        override.is_active = is_active
    session.commit()
    session.refresh(override)
    return override


def resolve_effective_price(session: Session, reseller_id, plan_id) -> dict:
    """Resolve the effective purchase price for a reseller + plan.

    Returns a dict with keys: plan_found, plan_active, enabled, price, source.
    Never trusts frontend-calculated prices.
    """
    plan = session.get(Plan, UUID(str(plan_id)))
    if plan is None:
        return {"plan_found": False, "plan_active": False, "enabled": False, "price": None, "source": None}

    if not plan.is_active:
        return {"plan_found": True, "plan_active": False, "enabled": False, "price": None, "source": None}

    override = get_reseller_plan_price(session, reseller_id, plan_id)
    if override is not None and override.is_active:
        return {"plan_found": True, "plan_active": True, "enabled": True, "price": override.price, "source": "RESELLER"}

    if plan.fallback_pricing_enabled:
        return {"plan_found": True, "plan_active": True, "enabled": True, "price": plan.default_purchase_price, "source": "BASE"}

    return {"plan_found": True, "plan_active": True, "enabled": False, "price": None, "source": None}
