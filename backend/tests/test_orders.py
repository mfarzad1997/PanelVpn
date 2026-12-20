from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.customer import Customer
from app.models.order import Order
from app.models.plan import Plan, ServerGroup  # noqa: F401
from app.models.server import Server
from app.models.subscription import Subscription  # noqa: F401
from app.models.reseller_plan_price import ResellerPlanPrice  # noqa: F401
from app.models.reseller_profile import ResellerProfile
from app.models.user import User
from app.models.wallet import Wallet
from app.models.wallet_transaction import WalletTransaction  # noqa: F401
from app.services import order_service
from app.services.order_service import create_reseller_order
from app.services.wallet_service import list_transactions


def _create_user(email: str, password: str, role: str = "SUPER_ADMIN") -> User:
    session = SessionLocal()
    user = User(email=email, hashed_password=hash_password(password), role=role, is_active=True)
    session.add(user)
    session.commit()
    session.refresh(user)
    session.close()
    return user


def _create_reseller(email: str, password: str, initial_balance: int) -> tuple:
    session = SessionLocal()
    user = User(email=email, hashed_password=hash_password(password), role="RESELLER", is_active=True)
    session.add(user)
    session.flush()
    profile = ResellerProfile(user_id=user.id, company_name="OrderCo")
    session.add(profile)
    session.flush()
    wallet = Wallet(reseller_id=profile.id, balance=initial_balance)
    session.add(wallet)
    session.commit()
    session.refresh(profile)
    session.refresh(wallet)
    session.close()
    return user.id, profile.id, wallet.id


def _create_customer(reseller_id) -> Customer:
    session = SessionLocal()
    customer = Customer(reseller_id=reseller_id, name="Test Customer", phone="09120000000", email="customer@test.local", notes="MVP customer")
    session.add(customer)
    session.commit()
    session.refresh(customer)
    session.close()
    return customer


def _create_plan(default_purchase_price: int = 60, quota: int = 60, duration: int = 30) -> Plan:
    session = SessionLocal()
    plan = Plan(
        name=f"Plan-{uuid4().hex}",
        description="",
        data_quota_gb=quota,
        duration_days=duration,
        default_purchase_price=default_purchase_price,
        fallback_pricing_enabled=True,
        is_active=True,
    )
    session.add(plan)
    session.commit()
    session.refresh(plan)
    session.close()
    return plan


def _create_server(status: str = "ACTIVE") -> Server:
    session = SessionLocal()
    from app.models.country import Country
    from app.models.hosting_provider import HostingProvider

    country = Country(name="Germany", code="DE")
    provider = HostingProvider(name=f"Provider-{uuid4().hex}")
    session.add(country)
    session.add(provider)
    session.commit()
    session.refresh(country)
    session.refresh(provider)
    server = Server(
        name=f"Server-{uuid4().hex}",
        country_id=country.id,
        hosting_provider_id=provider.id,
        hostname=f"vpn-{uuid4().hex}.example.com",
        public_ip="203.0.113.10",
        status=status,
        capacity=5,
        current_allocation=0,
        health_status="HEALTHY",
        maintenance=False,
    )
    session.add(server)
    session.commit()
    session.refresh(server)
    session.close()
    return server


def _login(client: TestClient, email: str, password: str) -> dict:
    response = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    return response.json()


def test_successful_purchase_with_sufficient_balance(client: TestClient) -> None:
    _create_user(email="admin@test.local", password="AdminPass123!")
    _, profile_id, wallet_id = _create_reseller(email="reseller1@test.local", password="ResellerPass123!", initial_balance=1000)
    from app.db.session import SessionLocal as _SL
    wallet_session = _SL()
    wallet = wallet_session.get(Wallet, wallet_id)
    wallet.balance = 1000
    wallet_session.commit()
    wallet_session.close()

    customer = _create_customer(reseller_id=profile_id)
    plan = _create_plan(default_purchase_price=60, quota=60, duration=30)
    server = _create_server(status="ACTIVE")
    token = _login(client, "reseller1@test.local", "ResellerPass123!")["access_token"]
    response = client.post("/api/v1/reseller/orders", json={"customer_id": str(customer.id), "plan_id": str(plan.id), "server_id": str(server.id), "idempotency_key": "idem-1"}, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["status"] == "COMPLETED"
    assert response.json()["provider_reference"] is not None
    wallet_session = SessionLocal()
    wallet = wallet_session.get(Wallet, wallet_id)
    assert wallet.balance == 940
    wallet_session.close()


def test_order_rejects_customer_owned_by_another_reseller(client: TestClient) -> None:
    _create_user(email="admin@test.local", password="AdminPass123!")
    _, profile_id, _ = _create_reseller(email="reseller1@test.local", password="ResellerPass123!", initial_balance=1000)
    _, other_profile_id, _ = _create_reseller(email="reseller2@test.local", password="ResellerPass123!", initial_balance=1000)
    customer = _create_customer(reseller_id=other_profile_id)
    plan = _create_plan()
    server = _create_server()
    token = _login(client, "reseller1@test.local", "ResellerPass123!")["access_token"]
    response = client.post("/api/v1/reseller/orders", json={"customer_id": str(customer.id), "plan_id": str(plan.id), "server_id": str(server.id), "idempotency_key": f"idem-{uuid4()}"}, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 400


def test_order_rejects_ineligible_server(client: TestClient) -> None:
    _create_user(email="admin@test.local", password="AdminPass123!")
    _, profile_id, _ = _create_reseller(email="reseller1@test.local", password="ResellerPass123!", initial_balance=1000)
    customer = _create_customer(reseller_id=profile_id)
    plan = _create_plan()
    server = _create_server(status="DISABLED")
    token = _login(client, "reseller1@test.local", "ResellerPass123!")["access_token"]
    response = client.post("/api/v1/reseller/orders", json={"customer_id": str(customer.id), "plan_id": str(plan.id), "server_id": str(server.id), "idempotency_key": f"idem-{uuid4()}"}, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 400


def test_purchase_rejected_insufficient_balance(client: TestClient) -> None:
    _create_user(email="admin@test.local", password="AdminPass123!")
    _, profile_id, wallet_id = _create_reseller(email="reseller1@test.local", password="ResellerPass123!", initial_balance=10)

    from app.db.session import SessionLocal as _SL
    wallet_session = _SL()
    wallet = wallet_session.get(Wallet, wallet_id)
    wallet.balance = 10
    wallet_session.commit()
    wallet_session.close()

    customer = _create_customer(reseller_id=profile_id)
    plan = _create_plan(default_purchase_price=60, quota=60, duration=30)
    server = _create_server(status="ACTIVE")

    token = _login(client, "reseller1@test.local", "ResellerPass123!")["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/v1/reseller/orders",
        json={"customer_id": str(customer.id), "plan_id": str(plan.id), "server_id": str(server.id), "idempotency_key": f"idem-{uuid4()}"},
        headers=headers,
    )

    assert response.status_code == 400
    assert "INSUFFICIENT_WALLET_BALANCE" in response.json()["detail"]


def test_exact_balance_purchase_succeeds(client: TestClient) -> None:
    _create_user(email="admin@test.local", password="AdminPass123!")
    _, profile_id, wallet_id = _create_reseller(email="reseller1@test.local", password="ResellerPass123!", initial_balance=60)

    from app.db.session import SessionLocal as _SL
    wallet_session = _SL()
    wallet = wallet_session.get(Wallet, wallet_id)
    wallet.balance = 60
    wallet_session.commit()
    wallet_session.close()

    customer = _create_customer(reseller_id=profile_id)
    plan = _create_plan(default_purchase_price=60, quota=60, duration=30)
    server = _create_server(status="ACTIVE")

    token = _login(client, "reseller1@test.local", "ResellerPass123!")["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/v1/reseller/orders",
        json={"customer_id": str(customer.id), "plan_id": str(plan.id), "server_id": str(server.id), "idempotency_key": f"idem-{uuid4()}"},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "COMPLETED"

    wallet_session = SessionLocal()
    wallet = wallet_session.get(Wallet, wallet_id)
    assert wallet.balance == 0
    wallet_session.close()


def test_failed_provider_refunds_wallet(client: TestClient) -> None:
    admin = _create_user(email="admin@test.local", password="AdminPass123!")
    _, profile_id, wallet_id = _create_reseller(email="reseller1@test.local", password="ResellerPass123!", initial_balance=1000)

    from app.db.session import SessionLocal as _SL
    wallet_session = _SL()
    wallet = wallet_session.get(Wallet, wallet_id)
    wallet.balance = 1000
    wallet_session.commit()
    wallet_session.close()

    customer = _create_customer(reseller_id=profile_id)
    plan = _create_plan(default_purchase_price=60, quota=60, duration=30)
    server = _create_server(status="ACTIVE")

    order_service.default_provider.fail_next = True

    order = create_reseller_order(
        session=SessionLocal(),
        reseller_id=profile_id,
        customer_id=customer.id,
        plan_id=plan.id,
        server_id=server.id,
        idempotency_key=f"idem-{uuid4()}",
        actor_id=admin.id,
    )
    order_service.default_provider.fail_next = False

    assert order.status == "FAILED"

    wallet_session = SessionLocal()
    wallet = wallet_session.get(Wallet, wallet_id)
    assert wallet.balance == 1000
    transactions = list_transactions(wallet_session, wallet_id)
    assert any(transaction.type == "REFUND" for transaction in transactions)
    wallet_session.close()


def test_duplicate_idempotency_key_returns_existing_order(client: TestClient) -> None:
    _create_user(email="admin@test.local", password="AdminPass123!")
    _, profile_id, wallet_id = _create_reseller(email="reseller1@test.local", password="ResellerPass123!", initial_balance=1000)

    customer = _create_customer(reseller_id=profile_id)
    plan = _create_plan(default_purchase_price=60, quota=60, duration=30)
    server = _create_server(status="ACTIVE")

    token = _login(client, "reseller1@test.local", "ResellerPass123!")["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    first = client.post(
        "/api/v1/reseller/orders",
        json={"customer_id": str(customer.id), "plan_id": str(plan.id), "server_id": str(server.id), "idempotency_key": "idem-dup"},
        headers=headers,
    )
    second = client.post(
        "/api/v1/reseller/orders",
        json={"customer_id": str(customer.id), "plan_id": str(plan.id), "server_id": str(server.id), "idempotency_key": "idem-dup"},
        headers=headers,
    )

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["id"] == second.json()["id"]

    from app.db.session import SessionLocal as _SL
    session = _SL()
    orders = session.query(Order).filter(Order.idempotency_key == "idem-dup").all()
    assert len(orders) == 1
    session.close()
