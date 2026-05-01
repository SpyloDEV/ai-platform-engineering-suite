from sqlalchemy.ext.asyncio import AsyncSession

from app.models.service import ObservabilityLog, ServiceHealthEvent
from app.repositories.platform import PlatformRepository


class ObservabilityService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = PlatformRepository(session)

    async def list_logs(
        self,
        *,
        user_id: str,
        workspace_id: str | None,
    ) -> list[ObservabilityLog]:
        return await self.repository.list_observability_logs(
            user_id=user_id,
            workspace_id=workspace_id,
        )

    async def list_health_events(
        self,
        *,
        user_id: str,
        workspace_id: str | None,
    ) -> list[ServiceHealthEvent]:
        return await self.repository.list_health_events(
            user_id=user_id,
            workspace_id=workspace_id,
        )
