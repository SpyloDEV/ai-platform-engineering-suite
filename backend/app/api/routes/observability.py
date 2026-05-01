from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.observability import HealthEventRead, ObservabilityLogRead
from app.services.observability_service import ObservabilityService
from app.websockets.manager import websocket_manager

router = APIRouter(prefix="/observability", tags=["Observability"])


@router.get("/logs", response_model=list[ObservabilityLogRead])
async def list_logs(
    current_user: CurrentUser,
    session: DbSession,
    workspace_id: str | None = Query(default=None),
) -> list[ObservabilityLogRead]:
    return await ObservabilityService(session).list_logs(
        user_id=current_user.id,
        workspace_id=workspace_id,
    )


@router.get("/health-events", response_model=list[HealthEventRead])
async def list_health_events(
    current_user: CurrentUser,
    session: DbSession,
    workspace_id: str | None = Query(default=None),
) -> list[HealthEventRead]:
    return await ObservabilityService(session).list_health_events(
        user_id=current_user.id,
        workspace_id=workspace_id,
    )


@router.websocket("/ws/{workspace_id}")
async def observability_socket(websocket: WebSocket, workspace_id: str) -> None:
    await websocket_manager.connect(workspace_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        websocket_manager.disconnect(workspace_id, websocket)
