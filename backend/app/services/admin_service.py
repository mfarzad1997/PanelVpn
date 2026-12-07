from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.user import User

SUPER_ADMIN_ROLE = "SUPER_ADMIN"


def ensure_admin(email: str, password: str) -> User:
    session = SessionLocal()
    try:
        admin = session.query(User).filter(User.email == email).first()
        if admin is None:
            admin = User(email=email, hashed_password=hash_password(password), role=SUPER_ADMIN_ROLE)
            session.add(admin)
            session.commit()
            session.refresh(admin)
        return admin
    finally:
        session.close()
