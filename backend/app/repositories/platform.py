from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.api_key import ApiKey
from app.models.enums import ApiKeyStatus
from app.models.incident import Incident, IncidentTimelineEntry
from app.models.policy import PolicyViolation
from app.models.service import (
    AIService,
    GatewayRequestLog,
    ObservabilityLog,
    ServiceHealthEvent,
)
from app.models.workspace import WorkspaceMember


class PlatformRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def ensure_workspace_member(self, *, workspace_id: str, user_id: str) -> bool:
        member = await self.session.scalar(
            select(WorkspaceMember.id).where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == user_id,
            )
        )
        return member is not None

    async def create_service(self, *, data: dict) -> AIService:
        service = AIService(**data)
        self.session.add(service)
        await self.session.flush()
        return service

    async def list_services(
        self,
        *,
        user_id: str,
        workspace_id: str | None,
    ) -> list[AIService]:
        filters = [WorkspaceMember.user_id == user_id]
        if workspace_id:
            filters.append(AIService.workspace_id == workspace_id)
        result = await self.session.execute(
            select(AIService)
            .join(
                WorkspaceMember, WorkspaceMember.workspace_id == AIService.workspace_id
            )
            .where(*filters)
            .order_by(AIService.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_service_for_user(
        self,
        *,
        service_id: str,
        user_id: str,
    ) -> AIService | None:
        result = await self.session.execute(
            select(AIService)
            .join(
                WorkspaceMember, WorkspaceMember.workspace_id == AIService.workspace_id
            )
            .where(AIService.id == service_id, WorkspaceMember.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_service_by_slug(self, *, service_slug: str) -> AIService | None:
        result = await self.session.execute(
            select(AIService).where(AIService.slug == service_slug)
        )
        return result.scalar_one_or_none()

    async def get_api_key_by_hash(self, *, key_hash: str) -> ApiKey | None:
        result = await self.session.execute(
            select(ApiKey).where(
                ApiKey.key_hash == key_hash,
                ApiKey.status == ApiKeyStatus.ACTIVE,
            )
        )
        return result.scalar_one_or_none()

    async def create_gateway_log(self, *, data: dict) -> GatewayRequestLog:
        log = GatewayRequestLog(**data)
        self.session.add(log)
        await self.session.flush()
        return log

    async def list_gateway_logs(
        self,
        *,
        user_id: str,
        workspace_id: str | None,
    ) -> list[GatewayRequestLog]:
        filters = [WorkspaceMember.user_id == user_id]
        if workspace_id:
            filters.append(GatewayRequestLog.workspace_id == workspace_id)
        result = await self.session.execute(
            select(GatewayRequestLog)
            .join(
                WorkspaceMember,
                WorkspaceMember.workspace_id == GatewayRequestLog.workspace_id,
            )
            .where(*filters)
            .order_by(GatewayRequestLog.created_at.desc())
            .limit(100)
        )
        return list(result.scalars().all())

    async def create_policy_violation(self, *, data: dict) -> PolicyViolation:
        violation = PolicyViolation(**data)
        self.session.add(violation)
        await self.session.flush()
        return violation

    async def list_policy_violations(
        self,
        *,
        user_id: str,
        workspace_id: str | None,
    ) -> list[PolicyViolation]:
        filters = [WorkspaceMember.user_id == user_id]
        if workspace_id:
            filters.append(PolicyViolation.workspace_id == workspace_id)
        result = await self.session.execute(
            select(PolicyViolation)
            .join(
                WorkspaceMember,
                WorkspaceMember.workspace_id == PolicyViolation.workspace_id,
            )
            .where(*filters)
            .order_by(PolicyViolation.created_at.desc())
        )
        return list(result.scalars().all())

    async def create_observability_log(self, *, data: dict) -> ObservabilityLog:
        log = ObservabilityLog(**data)
        self.session.add(log)
        await self.session.flush()
        return log

    async def list_observability_logs(
        self,
        *,
        user_id: str,
        workspace_id: str | None,
    ) -> list[ObservabilityLog]:
        filters = [WorkspaceMember.user_id == user_id]
        if workspace_id:
            filters.append(ObservabilityLog.workspace_id == workspace_id)
        result = await self.session.execute(
            select(ObservabilityLog)
            .join(
                WorkspaceMember,
                WorkspaceMember.workspace_id == ObservabilityLog.workspace_id,
            )
            .where(*filters)
            .order_by(ObservabilityLog.created_at.desc())
            .limit(100)
        )
        return list(result.scalars().all())

    async def create_health_event(self, *, data: dict) -> ServiceHealthEvent:
        event = ServiceHealthEvent(**data)
        self.session.add(event)
        await self.session.flush()
        return event

    async def list_health_events(
        self,
        *,
        user_id: str,
        workspace_id: str | None,
    ) -> list[ServiceHealthEvent]:
        filters = [WorkspaceMember.user_id == user_id]
        if workspace_id:
            filters.append(ServiceHealthEvent.workspace_id == workspace_id)
        result = await self.session.execute(
            select(ServiceHealthEvent)
            .join(
                WorkspaceMember,
                WorkspaceMember.workspace_id == ServiceHealthEvent.workspace_id,
            )
            .where(*filters)
            .order_by(ServiceHealthEvent.created_at.desc())
            .limit(100)
        )
        return list(result.scalars().all())

    async def create_incident(self, *, data: dict) -> Incident:
        incident = Incident(**data)
        self.session.add(incident)
        await self.session.flush()
        return incident

    async def get_incident_for_user(
        self,
        *,
        incident_id: str,
        user_id: str,
    ) -> Incident | None:
        result = await self.session.execute(
            select(Incident)
            .join(
                WorkspaceMember, WorkspaceMember.workspace_id == Incident.workspace_id
            )
            .where(Incident.id == incident_id, WorkspaceMember.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def list_incidents(
        self,
        *,
        user_id: str,
        workspace_id: str | None,
    ) -> list[Incident]:
        filters = [WorkspaceMember.user_id == user_id]
        if workspace_id:
            filters.append(Incident.workspace_id == workspace_id)
        result = await self.session.execute(
            select(Incident)
            .join(
                WorkspaceMember, WorkspaceMember.workspace_id == Incident.workspace_id
            )
            .where(*filters)
            .order_by(Incident.created_at.desc())
        )
        return list(result.scalars().all())

    async def create_incident_timeline(self, *, data: dict) -> IncidentTimelineEntry:
        entry = IncidentTimelineEntry(**data)
        self.session.add(entry)
        await self.session.flush()
        return entry

    async def analytics_overview(self, *, user_id: str, workspace_id: str) -> dict:
        filters = [
            WorkspaceMember.user_id == user_id,
            WorkspaceMember.workspace_id == workspace_id,
        ]
        total_services = await self.session.scalar(
            select(func.count(AIService.id))
            .join(
                WorkspaceMember, WorkspaceMember.workspace_id == AIService.workspace_id
            )
            .where(AIService.workspace_id == workspace_id, *filters)
        )
        total_requests = await self.session.scalar(
            select(func.count(GatewayRequestLog.id))
            .join(
                WorkspaceMember,
                WorkspaceMember.workspace_id == GatewayRequestLog.workspace_id,
            )
            .where(GatewayRequestLog.workspace_id == workspace_id, *filters)
        )
        total_cost = await self.session.scalar(
            select(func.sum(GatewayRequestLog.cost_usd))
            .join(
                WorkspaceMember,
                WorkspaceMember.workspace_id == GatewayRequestLog.workspace_id,
            )
            .where(GatewayRequestLog.workspace_id == workspace_id, *filters)
        )
        avg_latency = await self.session.scalar(
            select(func.avg(GatewayRequestLog.latency_ms))
            .join(
                WorkspaceMember,
                WorkspaceMember.workspace_id == GatewayRequestLog.workspace_id,
            )
            .where(GatewayRequestLog.workspace_id == workspace_id, *filters)
        )
        errors = await self.session.scalar(
            select(func.count(GatewayRequestLog.id))
            .join(
                WorkspaceMember,
                WorkspaceMember.workspace_id == GatewayRequestLog.workspace_id,
            )
            .where(
                GatewayRequestLog.workspace_id == workspace_id,
                GatewayRequestLog.status_code >= 400,
                *filters,
            )
        )
        requests = int(total_requests or 0)
        return {
            "total_services": int(total_services or 0),
            "total_requests": requests,
            "total_cost_usd": round(float(total_cost or 0), 4),
            "average_latency_ms": (
                round(float(avg_latency), 2) if avg_latency is not None else None
            ),
            "error_rate": (
                round((int(errors or 0) / requests) * 100, 2) if requests else 0.0
            ),
        }

    async def usage_timeline(
        self,
        *,
        user_id: str,
        workspace_id: str,
        days: int = 7,
    ) -> list[dict[str, int | str]]:
        since = datetime.now(UTC) - timedelta(days=days - 1)
        result = await self.session.execute(
            select(GatewayRequestLog.created_at, GatewayRequestLog.id)
            .join(
                WorkspaceMember,
                WorkspaceMember.workspace_id == GatewayRequestLog.workspace_id,
            )
            .where(
                GatewayRequestLog.workspace_id == workspace_id,
                WorkspaceMember.user_id == user_id,
                GatewayRequestLog.created_at >= since,
            )
        )
        counts: dict[str, int] = {}
        for created_at, _ in result.all():
            key = created_at.date().isoformat()
            counts[key] = counts.get(key, 0) + 1
        return [
            {
                "date": (since + timedelta(days=offset)).date().isoformat(),
                "requests": counts.get(
                    (since + timedelta(days=offset)).date().isoformat(),
                    0,
                ),
            }
            for offset in range(days)
        ]
