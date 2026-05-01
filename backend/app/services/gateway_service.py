import json
from datetime import UTC, datetime
from hashlib import sha256
from time import perf_counter
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    AuthenticationError,
    NotFoundError,
    PermissionDeniedError,
)
from app.core.rate_limit import RateLimitExceededError, rate_limit_key, rate_limiter
from app.models.api_key import ApiKey
from app.models.enums import LogLevel, ServiceStatus
from app.models.service import GatewayRequestLog
from app.repositories.platform import PlatformRepository
from app.services.audit_log_service import AuditLogService


class GatewayService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = PlatformRepository(session)
        self.audit_logs = AuditLogService(session)

    async def invoke(
        self,
        *,
        service_slug: str,
        raw_api_key: str,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        service = await self.repository.get_service_by_slug(service_slug=service_slug)
        if service is None:
            raise NotFoundError("Service route not found.")
        api_key = await self._authenticate_key(raw_api_key)
        if api_key.workspace_id != service.workspace_id:
            raise PermissionDeniedError("API key cannot access this workspace.")
        if (
            api_key.scopes
            and service.id not in api_key.scopes
            and service.slug not in api_key.scopes
        ):
            raise PermissionDeniedError("API key is not scoped to this service.")
        if service.status == ServiceStatus.OFFLINE:
            await self.audit_logs.record(
                action="gateway_request_failed",
                workspace_id=service.workspace_id,
                target_type="ai_service",
                target_id=service.id,
                metadata={"reason": "service_offline"},
            )
            raise PermissionDeniedError("Offline services cannot be invoked.")

        try:
            usage, _ = await rate_limiter.check(
                key=rate_limit_key(api_key.id),
                limit=api_key.requests_per_minute,
            )
        except RateLimitExceededError as exc:
            await self.audit_logs.record(
                action="rate_limit_exceeded",
                workspace_id=service.workspace_id,
                target_type="api_key",
                target_id=api_key.id,
            )
            raise PermissionDeniedError("API key rate limit exceeded.") from exc

        started = perf_counter()
        input_size = len(json.dumps(payload).encode())
        tokens_used = 320 + min(input_size, 1600) // 4
        cost_usd = round(tokens_used * 0.0000025, 6)
        output = {
            "service": service.slug,
            "environment": service.environment,
            "result": "mock_upstream_response",
            "request_usage_in_window": usage,
        }
        latency_ms = max(18, int((perf_counter() - started) * 1000) + 84)
        response_size = len(json.dumps(output).encode())
        log = await self.repository.create_gateway_log(
            data={
                "service_id": service.id,
                "api_key_id": api_key.id,
                "workspace_id": service.workspace_id,
                "user_id": None,
                "status_code": 200,
                "latency_ms": latency_ms,
                "request_size": input_size,
                "response_size": response_size,
                "tokens_used": tokens_used,
                "cost_usd": cost_usd,
            }
        )
        api_key.last_used_at = datetime.now(UTC)
        await self.repository.create_observability_log(
            data={
                "workspace_id": service.workspace_id,
                "service_id": service.id,
                "level": LogLevel.INFO,
                "message": f"Gateway invoked {service.slug}",
                "metadata_json": {"request_id": log.id, "latency_ms": latency_ms},
            }
        )
        return {
            "service_slug": service.slug,
            "request_id": log.id,
            "status_code": 200,
            "latency_ms": latency_ms,
            "tokens_used": tokens_used,
            "cost_usd": cost_usd,
            "output": output,
        }

    async def list_logs(
        self,
        *,
        user_id: str,
        workspace_id: str | None,
    ) -> list[GatewayRequestLog]:
        return await self.repository.list_gateway_logs(
            user_id=user_id,
            workspace_id=workspace_id,
        )

    async def usage(self, *, user_id: str, workspace_id: str) -> dict:
        logs = await self.repository.list_gateway_logs(
            user_id=user_id,
            workspace_id=workspace_id,
        )
        requests = len(logs)
        tokens = sum(log.tokens_used for log in logs)
        cost = sum(float(log.cost_usd) for log in logs)
        latency = sum(log.latency_ms for log in logs) / requests if requests else None
        return {
            "total_requests": requests,
            "total_tokens": tokens,
            "total_cost_usd": round(cost, 4),
            "average_latency_ms": round(latency, 2) if latency is not None else None,
        }

    async def _authenticate_key(self, raw_api_key: str) -> ApiKey:
        if not raw_api_key:
            raise AuthenticationError("Missing API key.")
        api_key = await self.repository.get_api_key_by_hash(
            key_hash=sha256(raw_api_key.encode()).hexdigest(),
        )
        if api_key is None:
            raise AuthenticationError("Invalid or revoked API key.")
        return api_key
