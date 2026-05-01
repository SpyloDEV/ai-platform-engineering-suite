from fastapi import APIRouter

from app.api.routes import (
    analytics,
    api_keys,
    audit_logs,
    auth,
    gateway,
    governance,
    incidents,
    observability,
    rate_limits,
    services,
    workspaces,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(workspaces.router)
api_router.include_router(services.router)
api_router.include_router(gateway.router)
api_router.include_router(analytics.router)
api_router.include_router(api_keys.router)
api_router.include_router(rate_limits.router)
api_router.include_router(observability.router)
api_router.include_router(governance.router)
api_router.include_router(incidents.router)
api_router.include_router(audit_logs.router)
