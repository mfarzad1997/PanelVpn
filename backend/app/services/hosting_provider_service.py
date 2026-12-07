from sqlalchemy.orm import Session

from app.models.hosting_provider import HostingProvider


def create_provider(session: Session, name: str, description: str = "") -> HostingProvider:
    provider = HostingProvider(name=name, description=description)
    session.add(provider)
    session.commit()
    session.refresh(provider)
    return provider


def list_providers(session: Session) -> list[HostingProvider]:
    return session.query(HostingProvider).order_by(HostingProvider.name.asc()).all()
