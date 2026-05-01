from datetime import UTC, datetime

from fastapi import APIRouter, Query, status

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.common import Message
from app.schemas.service import (
    AIServiceCreate,
    AIServiceRead,
    AIServiceUpdate,
    ServiceHealthRead,
)
from app.services.registry_service import RegistryService

router = APIRouter(prefix="/services", tags=["Service Registry"])


@router.post("", response_model=AIServiceRead, status_code=status.HTTP_201_CREATED)
async def create_service(
    payload: AIServiceCreate,
    current_user: CurrentUser,
    session: DbSession,
) -> AIServiceRead:
    service = await RegistryService(session).create_service(
        user_id=current_user.id,
        data=payload.model_dump(),
    )
    await session.commit()
    await session.refresh(service)
    return service


@router.get("", response_model=list[AIServiceRead])
async def list_services(
    current_user: CurrentUser,
    session: DbSession,
    workspace_id: str | None = Query(default=None),
) -> list[AIServiceRead]:
    return await RegistryService(session).list_services(
        user_id=current_user.id,
        workspace_id=workspace_id,
    )


@router.get("/{service_id}", response_model=AIServiceRead)
async def get_service(
    service_id: str,
    current_user: CurrentUser,
    session: DbSession,
) -> AIServiceRead:
    return await RegistryService(session).get_service(
        service_id=service_id,
        user_id=current_user.id,
    )


@router.patch("/{service_id}", response_model=AIServiceRead)
async def update_service(
    service_id: str,
    payload: AIServiceUpdate,
    current_user: CurrentUser,
    session: DbSession,
) -> AIServiceRead:
    service = await RegistryService(session).update_service(
        service_id=service_id,
        user_id=current_user.id,
        data=payload.model_dump(exclude_unset=True),
    )
    await session.commit()
    await session.refresh(service)
    return service


@router.delete("/{service_id}", response_model=Message)
async def delete_service(
    service_id: str,
    current_user: CurrentUser,
    session: DbSession,
) -> Message:
    service = await RegistryService(session).delete_service(
        service_id=service_id,
        user_id=current_user.id,
    )
    await session.delete(service)
    await session.commit()
    return Message(message="Service removed from catalog.")


@router.get("/{service_id}/health", response_model=ServiceHealthRead)
async def service_health(
    service_id: str,
    current_user: CurrentUser,
    session: DbSession,
) -> ServiceHealthRead:
    health = await RegistryService(session).health(
        service_id=service_id,
        user_id=current_user.id,
    )
    return ServiceHealthRead(**health, last_checked_at=datetime.now(UTC))
