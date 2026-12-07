from uuid import uuid4

from app.db.session import SessionLocal
from app.models.country import Country
from app.models.hosting_provider import HostingProvider
from app.models.server import Server
from app.services.server_service import create_server, is_server_eligible, update_server


def _create_server(
    status: str = "ACTIVE",
    capacity: int = 5,
    current_allocation: int = 0,
    health_status: str = "HEALTHY",
    maintenance: bool = False,
) -> Server:
    session = SessionLocal()
    country = Country(name="Germany", code="DE")
    provider = HostingProvider(name=f"Provider-{uuid4().hex}")
    session.add(country)
    session.add(provider)
    session.commit()
    session.refresh(country)
    session.refresh(provider)
    server = create_server(
        session=session,
        name=f"Server-{uuid4().hex}",
        country_id=country.id,
        hosting_provider_id=provider.id,
        hostname=f"vpn-{uuid4().hex}.example.com",
        public_ip="203.0.113.10",
        status=status,
        capacity=capacity,
        current_allocation=current_allocation,
        health_status=health_status,
        maintenance=maintenance,
    )
    session.close()
    return server


def test_eligible_server_allows_subscription() -> None:
    server = _create_server(status="ACTIVE", capacity=5, current_allocation=0, health_status="HEALTHY", maintenance=False)
    assert is_server_eligible(server) is True


def test_full_server_is_not_eligible() -> None:
    server = _create_server(status="ACTIVE", capacity=5, current_allocation=5, health_status="HEALTHY", maintenance=False)
    assert is_server_eligible(server) is False


def test_unhealthy_server_is_not_eligible() -> None:
    server = _create_server(status="ACTIVE", capacity=5, current_allocation=0, health_status="UNHEALTHY", maintenance=False)
    assert is_server_eligible(server) is False


def test_maintenance_server_is_not_eligible() -> None:
    server = _create_server(status="ACTIVE", capacity=5, current_allocation=0, health_status="HEALTHY", maintenance=True)
    assert is_server_eligible(server) is False


def test_disabled_server_is_not_eligible() -> None:
    server = _create_server(status="DISABLED", capacity=5, current_allocation=0, health_status="HEALTHY", maintenance=False)
    assert is_server_eligible(server) is False


def test_server_status_transition_updates_eligibility() -> None:
    server = _create_server(status="ACTIVE", capacity=5, current_allocation=0, health_status="HEALTHY", maintenance=False)
    updated = update_server(session=SessionLocal(), server_id=server.id, updates={"status": "FULL"})
    assert updated.status == "FULL"
    assert is_server_eligible(updated) is False
