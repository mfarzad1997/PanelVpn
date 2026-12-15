"""Country management: create / list."""

from sqlalchemy.orm import Session

from app.models.country import Country


def create_country(session: Session, name: str, code: str) -> Country:
    """Create a country record."""
    country = Country(name=name, code=code)
    session.add(country)
    session.commit()
    session.refresh(country)
    return country


def list_countries(session: Session) -> list[Country]:
    """List all countries ordered by name."""
    return session.query(Country).order_by(Country.name.asc()).all()
