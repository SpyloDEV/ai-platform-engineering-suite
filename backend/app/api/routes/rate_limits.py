from fastapi import APIRouter, Query

from app.api.dependencies import CurrentUser, DbSession
from app.core.rate_limit import rate_limit_key, rate_limiter
from app.schemas.rate_limit import RateLimitRead, RateLimitUpdate
from app.services.api_key_service import ApiKeyService

router = APIRouter(prefix="/rate-limits", tags=["Rate Limits"])


@router.get("", response_model=list[RateLimitRead])
async def list_rate_limits(
    current_user: CurrentUser,
    session: DbSession,
    workspace_id: str = Query(...),
) -> list[RateLimitRead]:
    keys = await ApiKeyService(session).list_api_keys(
        user_id=current_user.id,
        workspace_id=workspace_id,
    )
    rows = []
    for key in keys:
        usage, reset_at = await rate_limiter.current_usage(key=rate_limit_key(key.id))
        rows.append(
            RateLimitRead(
                api_key_id=key.id,
                requests_per_minute=key.requests_per_minute,
                current_usage=usage,
                window_resets_at=reset_at,
            )
        )
    return rows


@router.patch("/{api_key_id}", response_model=RateLimitRead)
async def update_rate_limit(
    api_key_id: str,
    payload: RateLimitUpdate,
    current_user: CurrentUser,
    session: DbSession,
) -> RateLimitRead:
    key = await ApiKeyService(session).repository.get_api_key_for_user(
        api_key_id=api_key_id,
        user_id=current_user.id,
    )
    if key is None:
        from app.core.exceptions import NotFoundError

        raise NotFoundError("API key not found.")
    key.requests_per_minute = payload.requests_per_minute
    await session.commit()
    usage, reset_at = await rate_limiter.current_usage(key=rate_limit_key(key.id))
    return RateLimitRead(
        api_key_id=key.id,
        requests_per_minute=key.requests_per_minute,
        current_usage=usage,
        window_resets_at=reset_at,
    )
