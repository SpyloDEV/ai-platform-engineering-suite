from fastapi import APIRouter, Query

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.policy import (
    PolicyEvaluationResult,
    PolicyRead,
    PolicyViolationRead,
)
from app.services.policy_service import PolicyService

router = APIRouter(prefix="/governance", tags=["Governance"])


@router.get("/policies", response_model=list[PolicyRead])
async def list_policies(session: DbSession) -> list[PolicyRead]:
    return PolicyService(session).list_policies()


@router.post("/evaluate/{service_id}", response_model=PolicyEvaluationResult)
async def evaluate_service(
    service_id: str,
    current_user: CurrentUser,
    session: DbSession,
) -> PolicyEvaluationResult:
    result = await PolicyService(session).evaluate(
        service_id=service_id,
        user_id=current_user.id,
    )
    await session.commit()
    return result


@router.get("/violations", response_model=list[PolicyViolationRead])
async def list_violations(
    current_user: CurrentUser,
    session: DbSession,
    workspace_id: str | None = Query(default=None),
) -> list[PolicyViolationRead]:
    return await PolicyService(session).list_violations(
        user_id=current_user.id,
        workspace_id=workspace_id,
    )
