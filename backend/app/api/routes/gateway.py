from fastapi import APIRouter, Header, Query

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.gateway import (
    GatewayInvokeRequest,
    GatewayInvokeResponse,
    GatewayRequestLogRead,
    GatewayUsageRead,
)
from app.services.gateway_service import GatewayService

router = APIRouter(prefix="/gateway", tags=["Gateway"])


@router.post("/{service_slug}/invoke", response_model=GatewayInvokeResponse)
async def invoke_service(
    service_slug: str,
    payload: GatewayInvokeRequest,
    session: DbSession,
    x_api_key: str = Header(default=""),
) -> GatewayInvokeResponse:
    response = await GatewayService(session).invoke(
        service_slug=service_slug,
        raw_api_key=x_api_key,
        payload=payload.model_dump(),
    )
    await session.commit()
    return GatewayInvokeResponse(**response)


@router.get("/logs", response_model=list[GatewayRequestLogRead])
async def list_gateway_logs(
    current_user: CurrentUser,
    session: DbSession,
    workspace_id: str | None = Query(default=None),
) -> list[GatewayRequestLogRead]:
    return await GatewayService(session).list_logs(
        user_id=current_user.id,
        workspace_id=workspace_id,
    )


@router.get("/usage", response_model=GatewayUsageRead)
async def gateway_usage(
    current_user: CurrentUser,
    session: DbSession,
    workspace_id: str = Query(...),
) -> GatewayUsageRead:
    return await GatewayService(session).usage(
        user_id=current_user.id,
        workspace_id=workspace_id,
    )
