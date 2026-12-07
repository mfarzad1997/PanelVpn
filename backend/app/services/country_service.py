from sqlalchemy.orm import Session

from app.models.country import Country


def create_country(session: Session, name: str, code: str) -> Country:
    country = Country(name=name, code=code)
    session.add(country)
    session.commit()
    session.refresh(country)
    return country


def list_countries(session: Session) -> list[Country]:
    return session.query(Country).order_by(Country.name.asc()).all()
