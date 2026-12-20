from fastapi.testclient import TestClient

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.reseller_profile import ResellerProfile
from app.models.user import User
from app.models.wallet import Wallet
from app.models.audit_log import AuditLog


def _create_user(email: str, password: str, role: str) -> User:
    session = SessionLocal()
    user = User(email=email, hashed_password=hash_password(password), role=role, is_active=True)
    session.add(user)
    session.commit()
    session.refresh(user)
    session.close()
    return user


def _create_reseller(email: str, password: str, company_name: str) -> Wallet:
    session = SessionLocal()
    user = User(email=email, hashed_password=hash_password(password), role="RESELLER", is_active=True)
    session.add(user)
    session.flush()
    profile = ResellerProfile(user_id=user.id, company_name=company_name)
    session.add(profile)
    session.flush()
    wallet = Wallet(reseller_id=profile.id, balance=0)
    session.add(wallet)
    session.commit()
    session.refresh(profile)
    session.refresh(wallet)
    session.close()
    return wallet


def _login(client: TestClient, email: str, password: str) -> dict:
    response = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    return response.json()


def test_admin_credit_updates_balance_and_creates_ledger_entry(client: TestClient) -> None:
    _create_user(email="admin@test.local", password="AdminPass123!", role="SUPER_ADMIN")
    wallet = _create_reseller(email="reseller1@test.local", password="ResellerPass123!", company_name="Acme VPN")

    token = _login(client, "admin@test.local", "AdminPass123!")["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(f"/api/v1/admin/resellers/{wallet.reseller_id}/wallet/credit", json={"amount": 1000, "description": "Initial credit"}, headers=headers)

    assert response.status_code == 200
    assert response.json()["balance"] == 1000

    transactions = client.get(f"/api/v1/admin/resellers/{wallet.reseller_id}/wallet/transactions", headers=headers).json()
    assert len(transactions) == 1
    assert transactions[0]["type"] == "CREDIT"
    assert transactions[0]["amount"] == 1000
    assert transactions[0]["balance_after"] == 1000

    session = SessionLocal()
    logs = session.query(AuditLog).filter(AuditLog.action == "WALLET_CREDIT").all()
    assert len(logs) == 1
    assert logs[0].target_id == str(wallet.reseller_id)
    session.close()


def test_admin_debit_reduces_balance(client: TestClient) -> None:
    _create_user(email="admin@test.local", password="AdminPass123!", role="SUPER_ADMIN")
    wallet = _create_reseller(email="reseller1@test.local", password="ResellerPass123!", company_name="Acme VPN")

    admin_token = _login(client, "admin@test.local", "AdminPass123!")["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    client.post(f"/api/v1/admin/resellers/{wallet.reseller_id}/wallet/credit", json={"amount": 1000}, headers=admin_headers)

    token = _login(client, "admin@test.local", "AdminPass123!")["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    response = client.post(f"/api/v1/admin/resellers/{wallet.reseller_id}/wallet/debit", json={"amount": 400}, headers=headers)

    assert response.status_code == 200
    assert response.json()["balance"] == 600

    transactions = client.get(f"/api/v1/admin/resellers/{wallet.reseller_id}/wallet/transactions", headers=headers).json()
    assert len(transactions) == 2
    debit_transaction = next(transaction for transaction in transactions if transaction["type"] == "DEBIT")
    assert debit_transaction["amount"] == 400
    assert debit_transaction["balance_after"] == 600


def test_admin_debit_insufficient_balance_returns_error(client: TestClient) -> None:
    _create_user(email="admin@test.local", password="AdminPass123!", role="SUPER_ADMIN")
    wallet = _create_reseller(email="reseller1@test.local", password="ResellerPass123!", company_name="Acme VPN")

    headers = {"Authorization": f"Bearer {_login(client, 'admin@test.local', 'AdminPass123!')['access_token']}"}
    client.post(f"/api/v1/admin/resellers/{wallet.reseller_id}/wallet/credit", json={"amount": 100}, headers=headers)

    response = client.post(f"/api/v1/admin/resellers/{wallet.reseller_id}/wallet/debit", json={"amount": 200}, headers=headers)

    assert response.status_code == 400
    assert "INSUFFICIENT_WALLET_BALANCE" in response.json()["detail"]

    transactions = client.get(f"/api/v1/admin/resellers/{wallet.reseller_id}/wallet/transactions", headers=headers).json()
    assert len(transactions) == 1


def test_admin_credit_rejects_negative_amount(client: TestClient) -> None:
    _create_user(email="admin@test.local", password="AdminPass123!", role="SUPER_ADMIN")
    wallet = _create_reseller(email="reseller1@test.local", password="ResellerPass123!", company_name="Acme VPN")

    response = client.post(f"/api/v1/admin/resellers/{wallet.reseller_id}/wallet/credit", json={"amount": -5}, headers={"Authorization": f"Bearer {_login(client, 'admin@test.local', 'AdminPass123!')['access_token']}"})

    assert response.status_code == 400


def test_admin_debit_rejects_negative_amount(client: TestClient) -> None:
    _create_user(email="admin@test.local", password="AdminPass123!", role="SUPER_ADMIN")
    wallet = _create_reseller(email="reseller1@test.local", password="ResellerPass123!", company_name="Acme VPN")

    headers = {"Authorization": f"Bearer {_login(client, 'admin@test.local', 'AdminPass123!')['access_token']}"}
    client.post(f"/api/v1/admin/resellers/{wallet.reseller_id}/wallet/credit", json={"amount": 100}, headers=headers)

    response = client.post(f"/api/v1/admin/resellers/{wallet.reseller_id}/wallet/debit", json={"amount": -5}, headers=headers)

    assert response.status_code == 400


def test_wallet_transactions_preserve_history(client: TestClient) -> None:
    _create_user(email="admin@test.local", password="AdminPass123!", role="SUPER_ADMIN")
    wallet = _create_reseller(email="reseller1@test.local", password="ResellerPass123!", company_name="Acme VPN")

    headers = {"Authorization": f"Bearer {_login(client, 'admin@test.local', 'AdminPass123!')['access_token']}"}
    client.post(f"/api/v1/admin/resellers/{wallet.reseller_id}/wallet/credit", json={"amount": 100}, headers=headers)
    client.post(f"/api/v1/admin/resellers/{wallet.reseller_id}/wallet/credit", json={"amount": 50}, headers=headers)
    client.post(f"/api/v1/admin/resellers/{wallet.reseller_id}/wallet/debit", json={"amount": 30}, headers=headers)

    transactions = client.get(f"/api/v1/admin/resellers/{wallet.reseller_id}/wallet/transactions", headers=headers).json()

    assert len(transactions) == 3
    types = [transaction["type"] for transaction in transactions]
    assert "CREDIT" in types
    assert "DEBIT" in types


def test_reseller_cannot_use_admin_wallet_endpoints(client: TestClient) -> None:
    _create_user(email="admin@test.local", password="AdminPass123!", role="SUPER_ADMIN")
    wallet = _create_reseller(email="reseller1@test.local", password="ResellerPass123!", company_name="Acme VPN")

    token = _login(client, "reseller1@test.local", "ResellerPass123!")["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(f"/api/v1/admin/resellers/{wallet.reseller_id}/wallet/credit", json={"amount": 100}, headers=headers)

    assert response.status_code == 403
