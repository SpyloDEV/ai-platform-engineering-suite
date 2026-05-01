from fastapi import APIRouter, Query

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.analytics import (
    AnalyticsOverview,
    CostBreakdown,
    ErrorOverview,
    LatencyOverview,
    UsageTimelinePoint,
)
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview", response_model=AnalyticsOverview)
async def overview(
    current_user: CurrentUser,
    session: DbSession,
    workspace_id: str = Query(...),
) -> AnalyticsOverview:
    return await AnalyticsService(session).overview(
        user_id=current_user.id,
        workspace_id=workspace_id,
    )


@router.get("/usage", response_model=list[UsageTimelinePoint])
async def usage(
    current_user: CurrentUser,
    session: DbSession,
    workspace_id: str = Query(...),
) -> list[UsageTimelinePoint]:
    return await AnalyticsService(session).usage_timeline(
        user_id=current_user.id,
        workspace_id=workspace_id,
    )


@router.get("/costs", response_model=CostBreakdown)
async def costs(
    current_user: CurrentUser,
    session: DbSession,
    workspace_id: str = Query(...),
) -> CostBreakdown:
    return await AnalyticsService(session).costs(
        user_id=current_user.id,
        workspace_id=workspace_id,
    )


@router.get("/latency", response_model=LatencyOverview)
async def latency(
    current_user: CurrentUser,
    session: DbSession,
    workspace_id: str = Query(...),
) -> LatencyOverview:
    return await AnalyticsService(session).latency(
        user_id=current_user.id,
        workspace_id=workspace_id,
    )


@router.get("/errors", response_model=ErrorOverview)
async def errors(
    current_user: CurrentUser,
    session: DbSession,
    workspace_id: str = Query(...),
) -> ErrorOverview:
    return await AnalyticsService(session).errors(
        user_id=current_user.id,
        workspace_id=workspace_id,
    )
