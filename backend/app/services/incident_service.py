from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, PermissionDeniedError
from app.models.enums import IncidentStatus
from app.models.incident import Incident, IncidentTimelineEntry
from app.repositories.platform import PlatformRepository
from app.services.audit_log_service import AuditLogService


class IncidentService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = PlatformRepository(session)
        self.audit_logs = AuditLogService(session)

    async def create_incident(self, *, user_id: str, data: dict) -> Incident:
        workspace_id = data["workspace_id"]
        if not await self.repository.ensure_workspace_member(
            workspace_id=workspace_id,
            user_id=user_id,
        ):
            raise PermissionDeniedError("You do not have access to this workspace.")
        incident = await self.repository.create_incident(
            data={**data, "started_at": datetime.now(UTC)}
        )
        await self.audit_logs.record(
            action="incident_created",
            workspace_id=workspace_id,
            actor_id=user_id,
            target_type="incident",
            target_id=incident.id,
        )
        return incident

    async def list_incidents(
        self,
        *,
        user_id: str,
        workspace_id: str | None,
    ) -> list[Incident]:
        return await self.repository.list_incidents(
            user_id=user_id,
            workspace_id=workspace_id,
        )

    async def get_incident(self, *, incident_id: str, user_id: str) -> Incident:
        incident = await self.repository.get_incident_for_user(
            incident_id=incident_id,
            user_id=user_id,
        )
        if incident is None:
            raise NotFoundError("Incident not found.")
        return incident

    async def update_incident(
        self,
        *,
        incident_id: str,
        user_id: str,
        data: dict,
    ) -> Incident:
        incident = await self.get_incident(incident_id=incident_id, user_id=user_id)
        for field, value in data.items():
            setattr(incident, field, value)
        if incident.status == IncidentStatus.RESOLVED and incident.resolved_at is None:
            incident.resolved_at = datetime.now(UTC)
        return incident

    async def add_timeline_entry(
        self,
        *,
        incident_id: str,
        user_id: str,
        message: str,
    ) -> IncidentTimelineEntry:
        incident = await self.get_incident(incident_id=incident_id, user_id=user_id)
        return await self.repository.create_incident_timeline(
            data={
                "incident_id": incident.id,
                "actor_id": user_id,
                "message": message,
            }
        )
