import re

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, PermissionDeniedError
from app.models.enums import ServiceEnvironment, WorkspaceRole
from app.models.service import AIService
from app.repositories.platform import PlatformRepository
from app.repositories.workspaces import WorkspaceRepository
from app.services.audit_log_service import AuditLogService


def _slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


class RegistryService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = PlatformRepository(session)
        self.workspaces = WorkspaceRepository(session)
        self.audit_logs = AuditLogService(session)

    async def create_service(self, *, user_id: str, data: dict) -> AIService:
        workspace_id = data["workspace_id"]
        member = await self.workspaces.get_member(
            workspace_id=workspace_id, user_id=user_id
        )
        if member is None:
            raise PermissionDeniedError("You do not have access to this workspace.")
        if data.get(
            "environment"
        ) == ServiceEnvironment.PRODUCTION and member.role not in {
            WorkspaceRole.PLATFORM_OWNER,
            WorkspaceRole.ADMIN,
            WorkspaceRole.OWNER,
        }:
            raise PermissionDeniedError(
                "Admin role is required for production services."
            )
        service = await self.repository.create_service(
            data={**data, "slug": _slugify(data["name"]), "created_by": user_id}
        )
        await self.audit_logs.record(
            action="service_created",
            workspace_id=workspace_id,
            actor_id=user_id,
            target_type="ai_service",
            target_id=service.id,
        )
        return service

    async def list_services(
        self,
        *,
        user_id: str,
        workspace_id: str | None,
    ) -> list[AIService]:
        return await self.repository.list_services(
            user_id=user_id,
            workspace_id=workspace_id,
        )

    async def get_service(self, *, service_id: str, user_id: str) -> AIService:
        service = await self.repository.get_service_for_user(
            service_id=service_id,
            user_id=user_id,
        )
        if service is None:
            raise NotFoundError("Service not found.")
        return service

    async def update_service(
        self,
        *,
        service_id: str,
        user_id: str,
        data: dict,
    ) -> AIService:
        service = await self.get_service(service_id=service_id, user_id=user_id)
        if data.get("environment") == ServiceEnvironment.PRODUCTION:
            member = await self.workspaces.get_member(
                workspace_id=service.workspace_id,
                user_id=user_id,
            )
            if member is None or member.role not in {
                WorkspaceRole.PLATFORM_OWNER,
                WorkspaceRole.ADMIN,
                WorkspaceRole.OWNER,
            }:
                raise PermissionDeniedError(
                    "Admin role is required for production services."
                )
        if "name" in data:
            service.slug = _slugify(data["name"])
        for field, value in data.items():
            setattr(service, field, value)
        await self.audit_logs.record(
            action="service_updated",
            workspace_id=service.workspace_id,
            actor_id=user_id,
            target_type="ai_service",
            target_id=service.id,
        )
        return service

    async def delete_service(self, *, service_id: str, user_id: str) -> AIService:
        service = await self.get_service(service_id=service_id, user_id=user_id)
        return service

    async def health(self, *, service_id: str, user_id: str) -> dict:
        service = await self.get_service(service_id=service_id, user_id=user_id)
        if service.status.value == "offline":
            latency = 0
        elif service.status.value == "degraded":
            latency = 940
        else:
            latency = 128
        return {
            "service_id": service.id,
            "status": service.status,
            "latency_ms": latency,
            "checks": {
                "gateway": service.status.value != "offline",
                "policy": bool(service.owner_team and service.version),
                "upstream": service.base_url or "mock://upstream",
            },
        }
