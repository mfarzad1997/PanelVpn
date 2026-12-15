"""Server management: create / list / get / update / eligibility checks.

Only ACTIVE, non-maintenance, HEALTHY servers with free capacity are eligible.
"""

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.server import Server


def create_server(
    session: Session,
    name: str,
    country_id,
    hosting_provider_id,
    hostname: str,
    public_ip: str | None = None,
    status: str = "ACTIVE",
    capacity: int = 0,
    current_allocation: int = 0,
    health_status: str = "HEALTHY",
    maintenance: bool = False,
) -> Server:
    """Create a new server record."""
    server = Server(
        name=name,
        country_id=country_id,
        hosting_provider_id=hosting_provider_id,
        hostname=hostname,
        public_ip=public_ip,
        status=status,
        capacity=capacity,
        current_allocation=current_allocation,
        health_status=health_status,
        maintenance=maintenance,
    )
    session.add(server)
    session.commit()
    session.refresh(server)
    return server


def list_servers(session: Session) -> list[Server]:
    """List all servers ordered by name."""
    return session.query(Server).order_by(Server.name.asc()).all()


def get_server(session: Session, server_id) -> Server | None:
    """Get a server by id."""
    return session.get(Server, UUID(str(server_id)))


def update_server(session: Session, server_id, updates: dict) -> Server:
    """Update mutable server fields (status, capacity, health, maintenance, …)."""
    server = get_server(session, server_id)
    if server is None:
        raise ValueError("Server not found")
    for field, value in updates.items():
        if hasattr(server, field):
            setattr(server, field, value)
    server.updated_at = datetime.now(timezone.utc)
    session.commit()
    session.refresh(server)
    return server


def is_server_eligible(server: Server) -> bool:
    """Return True if the server can receive new subscriptions."""
    return (
        server.status == "ACTIVE"
        and not server.maintenance
        and server.health_status == "HEALTHY"
        and server.capacity > 0
        and (server.current_allocation or 0) < server.capacity
    )
