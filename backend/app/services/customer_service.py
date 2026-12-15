"""Customer management for resellers (create / list / get / update)."""

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.customer import Customer


def create_customer(
    session: Session,
    reseller_id,
    name: str,
    phone: str | None = None,
    email: str | None = None,
    notes: str | None = None,
) -> Customer:
    """Create a customer belonging to ``reseller_id``."""
    customer = Customer(reseller_id=reseller_id, name=name, phone=phone, email=email, notes=notes)
    session.add(customer)
    session.commit()
    session.refresh(customer)
    return customer


def list_customers(session: Session, reseller_id) -> list[Customer]:
    """List all customers of a reseller, newest first."""
    return (
        session.query(Customer)
        .filter(Customer.reseller_id == UUID(str(reseller_id)))
        .order_by(Customer.created_at.desc())
        .all()
    )


def get_customer(session: Session, customer_id, reseller_id) -> Customer | None:
    """Get a customer by id, enforcing reseller ownership."""
    return (
        session.query(Customer)
        .filter(
            Customer.id == UUID(str(customer_id)),
            Customer.reseller_id == UUID(str(reseller_id)),
        )
        .one_or_none()
    )


def update_customer(session: Session, customer_id, reseller_id, updates: dict) -> Customer | None:
    """Update a customer's fields, enforcing reseller ownership."""
    customer = get_customer(session, customer_id, reseller_id)
    if customer is None:
        return None
    for field, value in updates.items():
        if hasattr(customer, field):
            setattr(customer, field, value)
    customer.updated_at = datetime.now(timezone.utc)
    session.commit()
    session.refresh(customer)
    return customer
