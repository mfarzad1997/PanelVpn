from app.core.config import settings
from app.services.admin_service import ensure_admin


def main() -> None:
    admin = ensure_admin(email=settings.ADMIN_SEED_EMAIL, password=settings.ADMIN_SEED_PASSWORD)
    print(f"Super admin ensured: {admin.email} role={admin.role}")


if __name__ == "__main__":
    main()
