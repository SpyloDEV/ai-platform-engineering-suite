from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.platform import PlatformRepository


class AnalyticsService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = PlatformRepository(session)

    async def overview(self, *, user_id: str, workspace_id: str) -> dict:
        return await self.repository.analytics_overview(
            user_id=user_id,
            workspace_id=workspace_id,
        )

    async def usage_timeline(
        self,
        *,
        user_id: str,
        workspace_id: str,
        days: int = 7,
    ) -> list[dict]:
        return await self.repository.usage_timeline(
            user_id=user_id,
            workspace_id=workspace_id,
            days=days,
        )

    async def costs(self, *, user_id: str, workspace_id: str) -> dict:
        overview = await self.overview(user_id=user_id, workspace_id=workspace_id)
        return {
            "workspace_id": workspace_id,
            "total_cost_usd": overview["total_cost_usd"],
        }

    async def latency(self, *, user_id: str, workspace_id: str) -> dict:
        overview = await self.overview(user_id=user_id, workspace_id=workspace_id)
        avg = overview["average_latency_ms"]
        return {
            "average_latency_ms": avg,
            "p95_latency_ms": round(avg * 1.8, 2) if avg else None,
        }

    async def errors(self, *, user_id: str, workspace_id: str) -> dict:
        overview = await self.overview(user_id=user_id, workspace_id=workspace_id)
        failed = int(round(overview["total_requests"] * (overview["error_rate"] / 100)))
        return {"error_rate": overview["error_rate"], "failed_requests": failed}
