"""Hosting provider management: create / list (mock records for MVP)."""

from sqlalchemy.orm import Session

from app.models.hosting_provider import HostingProvider


def create_provider(session: Session, name: str, description: str = "") -> HostingProvider:
    """Create a hosting provider record."""
    provider = HostingProvider(name=name, description=description)
    session.add(provider)
    session.commit()
    session.refresh(provider)
    return provider


def list_providers(session: Session) -> list[HostingProvider]:
    """List all hosting providers ordered by name."""
    return session.query(HostingProvider).order_by(HostingProvider.name.asc()).all()
