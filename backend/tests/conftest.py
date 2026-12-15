import os

os.environ["DATABASE_URL"] = "sqlite:////tmp/opencode/panelvpn-test.db"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.db.base import Base
from app.db.session import engine
from app.models.country import Country  # noqa: F401
from app.models.customer import Customer  # noqa: F401
from app.models.hosting_provider import HostingProvider  # noqa: F401
from app.models.order import Order  # noqa: F401
from app.models.plan import Plan, ServerGroup  # noqa: F401
from app.models.reseller_plan_price import ResellerPlanPrice  # noqa: F401
from app.models.reseller_profile import ResellerProfile  # noqa: F401
from app.models.server import Server  # noqa: F401
from app.models.subscription import Subscription  # noqa: F401
from app.models.user import User  # noqa: F401
from app.models.wallet import Wallet  # noqa: F401
from app.models.wallet_transaction import WalletTransaction  # noqa: F401
from app.models.audit_log import AuditLog  # noqa: F401
from app.main import app

Base.metadata.create_all(bind=engine)


@pytest.fixture(autouse=True)
def _reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app)
