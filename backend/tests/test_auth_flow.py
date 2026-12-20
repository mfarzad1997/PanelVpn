from fastapi.testclient import TestClient

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.user import User


def _create_user(email: str, password: str, role: str) -> User:
    session = SessionLocal()
    user = User(email=email, hashed_password=hash_password(password), role=role, is_active=True)
    session.add(user)
    session.commit()
    session.refresh(user)
    session.close()
    return user


def test_login_success(client: TestClient) -> None:
    _create_user(email="admin@test.local", password="AdminPass123!", role="SUPER_ADMIN")

    response = client.post("/api/v1/auth/login", json={"email": "admin@test.local", "password": "AdminPass123!"})

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["role"] == "SUPER_ADMIN"
    assert body["access_token"]


def test_login_rejects_wrong_password(client: TestClient) -> None:
    _create_user(email="admin@test.local", password="AdminPass123!", role="SUPER_ADMIN")

    response = client.post("/api/v1/auth/login", json={"email": "admin@test.local", "password": "WrongPass123!"})

    assert response.status_code == 401


def test_login_rejects_unknown_user(client: TestClient) -> None:
    response = client.post("/api/v1/auth/login", json={"email": "ghost@test.local", "password": "Whatever123!"})

    assert response.status_code == 401


def test_me_returns_current_user(client: TestClient) -> None:
    _create_user(email="admin@test.local", password="AdminPass123!", role="SUPER_ADMIN")

    login_response = client.post("/api/v1/auth/login", json={"email": "admin@test.local", "password": "AdminPass123!"})
    token = login_response.json()["access_token"]

    response = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert response.json()["email"] == "admin@test.local"
    assert response.json()["role"] == "SUPER_ADMIN"


def test_me_without_token_returns_401(client: TestClient) -> None:
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_logout_revokes_access_token(client: TestClient) -> None:
    _create_user(email="logout@test.local", password="AdminPass123!", role="SUPER_ADMIN")
    token = client.post("/api/v1/auth/login", json={"email": "logout@test.local", "password": "AdminPass123!"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    assert client.post("/api/v1/auth/logout", headers=headers).status_code == 200
    assert client.get("/api/v1/auth/me", headers=headers).status_code == 401


def test_admin_endpoint_allows_super_admin(client: TestClient) -> None:
    _create_user(email="admin@test.local", password="AdminPass123!", role="SUPER_ADMIN")

    login_response = client.post("/api/v1/auth/login", json={"email": "admin@test.local", "password": "AdminPass123!"})
    token = login_response.json()["access_token"]

    response = client.get("/api/v1/admin/overview", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200


def test_admin_endpoint_forbids_reseller(client: TestClient) -> None:
    _create_user(email="reseller@test.local", password="ResellerPass123!", role="RESELLER")

    login_response = client.post("/api/v1/auth/login", json={"email": "reseller@test.local", "password": "ResellerPass123!"})
    token = login_response.json()["access_token"]

    response = client.get("/api/v1/admin/overview", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 403
