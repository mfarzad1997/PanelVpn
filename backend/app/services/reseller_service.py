"""Reseller provisioning: create user + reseller profile + wallet in one transaction."""

from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.reseller_profile import ResellerProfile
from app.models.user import User
from app.models.wallet import Wallet


def create_reseller(session: Session, email: str, password: str, company_name: str) -> ResellerProfile:
    """Create a RESELLER user, profile, and zero-balance wallet atomically."""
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
    return profile
