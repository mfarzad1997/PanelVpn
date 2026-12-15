"""Plan management: create / list / get / update."""

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.plan import Plan


def create_plan(
    session: Session,
    name: str,
    description: str = "",
    data_quota_gb: int | None = None,
    duration_days: int | None = None,
    default_purchase_price: int = 0,
    fallback_pricing_enabled: bool = True,
    is_active: bool = True,
) -> Plan:
    """Create a new subscription plan."""
    plan = Plan(
        name=name,
        description=description,
        data_quota_gb=data_quota_gb,
        duration_days=duration_days,
        default_purchase_price=default_purchase_price,
        fallback_pricing_enabled=fallback_pricing_enabled,
        is_active=is_active,
    )
    session.add(plan)
    session.commit()
    session.refresh(plan)
    return plan


def list_plans(session: Session) -> list[Plan]:
    """List all plans ordered by name."""
    return session.query(Plan).order_by(Plan.name.asc()).all()


def get_plan(session: Session, plan_id) -> Plan | None:
    """Get a plan by id."""
    return session.get(Plan, UUID(str(plan_id)))


def update_plan(session: Session, plan_id, updates: dict) -> Plan:
    """Update mutable plan fields."""
    plan = get_plan(session, plan_id)
    if plan is None:
        raise ValueError("Plan not found")
    for field, value in updates.items():
        if hasattr(plan, field):
            setattr(plan, field, value)
    plan.updated_at = datetime.now(timezone.utc)
    session.commit()
    session.refresh(plan)
    return plan
