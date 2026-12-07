from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.plan import Plan, ServerGroup  # noqa: F401
from app.models.reseller_plan_price import ResellerPlanPrice  # noqa: F401
from app.models.reseller_profile import ResellerProfile
from app.models.user import User
from app.models.wallet import Wallet  # noqa: F401
from app.models.wallet_transaction import WalletTransaction  # noqa: F401
from app.services.plan_service import create_plan, update_plan
from app.services.pricing_service import resolve_effective_price, set_reseller_plan_price


def _create_plan(
    session: Session,
    name: str,
    default_purchase_price: int,
    fallback_pricing_enabled: bool = True,
    is_active: bool = True,
) -> Plan:
    plan = Plan(
        name=name,
        description="",
        data_quota_gb=60,
        duration_days=30,
        default_purchase_price=default_purchase_price,
        fallback_pricing_enabled=fallback_pricing_enabled,
        is_active=is_active,
    )
    session.add(plan)
    session.commit()
    session.refresh(plan)
    return plan


def _create_reseller_profile() -> ResellerProfile:
    session = SessionLocal()
    user = User(email=f"reseller-{uuid4()}@test.local", hashed_password=hash_password("ResellerPass123!"), role="RESELLER", is_active=True)
    session.add(user)
    session.flush()
    profile = ResellerProfile(user_id=user.id, company_name="TestCompany")
    session.add(profile)
    session.flush()
    session.commit()
    session.refresh(profile)
    session.close()
    return profile


def test_reseller_specific_price_takes_precedence() -> None:
    session = SessionLocal()
    plan = _create_plan(session=session, name="Standard", default_purchase_price=60, fallback_pricing_enabled=True)
    profile = _create_reseller_profile()

    override = set_reseller_plan_price(session=session, reseller_id=profile.id, plan_id=plan.id, price=100)

    resolved_own = resolve_effective_price(session=session, reseller_id=profile.id, plan_id=plan.id)
    resolved_other = resolve_effective_price(session=session, reseller_id=uuid4(), plan_id=plan.id)

    assert override.price == 100
    assert override.is_active is True
    assert resolved_own["enabled"] is True
    assert resolved_own["price"] == 100
    assert resolved_own["source"] == "RESELLER"
    assert resolved_other["enabled"] is True
    assert resolved_other["price"] == 60
    assert resolved_other["source"] == "BASE"


def test_base_price_fallback_only_when_enabled() -> None:
    session = SessionLocal()
    plan = _create_plan(session=session, name="Starter", default_purchase_price=30, fallback_pricing_enabled=False)

    resolved_before = resolve_effective_price(session=session, reseller_id=uuid4(), plan_id=plan.id)
    assert resolved_before["enabled"] is False

    update_plan(session=session, plan_id=plan.id, updates={"fallback_pricing_enabled": True})
    resolved_after = resolve_effective_price(session=session, reseller_id=uuid4(), plan_id=plan.id)

    assert resolved_after["enabled"] is True
    assert resolved_after["price"] == 30
    assert resolved_after["source"] == "BASE"


def test_disabled_plan_cannot_be_purchased() -> None:
    session = SessionLocal()
    plan = _create_plan(session=session, name="Premium", default_purchase_price=200, fallback_pricing_enabled=True, is_active=False)

    resolved = resolve_effective_price(session=session, reseller_id=uuid4(), plan_id=plan.id)

    assert resolved["enabled"] is False


def test_admin_set_reseller_plan_price_endpoint(client: TestClient) -> None:
    from app.core.security import hash_password as _hash
    from app.db.session import SessionLocal as _SL
    from app.models.plan import Plan as _Plan
    from app.models.reseller_profile import ResellerProfile as _RP
    from app.models.user import User as _User
    from app.models.wallet import Wallet as _Wallet
    from app.services.plan_service import create_plan
    from app.services.reseller_service import create_reseller as _create_reseller

    session = _SL()
    plan = create_plan(session=session, name="Professional", default_purchase_price=90, fallback_pricing_enabled=True)
    profile = _create_reseller(
        session=session,
        email=f"reseller-{uuid4()}@test.local",
        password="ResellerPass123!",
        company_name="PricingCo",
    )

    admin = _User(email="admin@test.local", hashed_password=_hash("AdminPass123!"), role="SUPER_ADMIN", is_active=True)
    session.add(admin)
    session.commit()
    session.refresh(admin)
    session.close()

    token = client.post("/api/v1/auth/login", json={"email": "admin@test.local", "password": "AdminPass123!"})
    assert token.status_code == 200
    headers = {"Authorization": f"Bearer {token.json()['access_token']}"}

    response = client.put(f"/api/v1/admin/resellers/{profile.id}/pricing/{plan.id}", json={"price": 150, "is_active": True}, headers=headers)

    assert response.status_code == 200
    assert response.json()["price"] == 150
    assert response.json()["is_active"] is True
