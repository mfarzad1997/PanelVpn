"""PanelVpn FastAPI application.

Creates the FastAPI app instance and registers all API routers under the
``/api/v1`` prefix:

- ``health``        — backend health check
- ``auth``          — login / logout / me
- ``admin``         — super admin operations (resellers, wallet, plans, servers, …)
- ``plans``         — public plan list for authenticated users
- ``reseller``      — reseller operations (wallet, customers, orders, subscriptions)
"""

from fastapi import FastAPI

from app.api.admin import router as admin_router
from app.api.auth import router as auth_router
from app.api.health import router as health_router
from app.api.plans import router as plans_router
from app.api.reseller import router as reseller_router

app = FastAPI(
    title="PanelVpn API",
    version="0.1.0",
    description="Local MVP backend for the PanelVpn platform",
)

app.include_router(health_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(admin_router, prefix="/api/v1")
app.include_router(plans_router, prefix="/api/v1")
app.include_router(reseller_router, prefix="/api/v1")
