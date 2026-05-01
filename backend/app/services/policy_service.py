from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import (
    PolicySeverity,
    PolicyStatus,
    ServiceEnvironment,
    ServiceStatus,
)
from app.models.policy import PolicyViolation
from app.repositories.platform import PlatformRepository
from app.services.audit_log_service import AuditLogService
from app.services.registry_service import RegistryService

POLICIES = [
    {
        "code": "production_owner_required",
        "severity": PolicySeverity.BLOCKER,
        "description": "Production services must have an owner team.",
    },
    {
        "code": "version_required",
        "severity": PolicySeverity.ERROR,
        "description": "Services must publish a version.",
    },
    {
        "code": "offline_invoke_blocked",
        "severity": PolicySeverity.BLOCKER,
        "description": "Offline services cannot be invoked through the gateway.",
    },
]


class PolicyService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = PlatformRepository(session)
        self.registry = RegistryService(session)
        self.audit_logs = AuditLogService(session)

    def list_policies(self) -> list[dict]:
        return POLICIES

    async def evaluate(self, *, service_id: str, user_id: str) -> dict:
        service = await self.registry.get_service(
            service_id=service_id, user_id=user_id
        )
        violations: list[PolicyViolation] = []
        checks = [
            (
                service.environment == ServiceEnvironment.PRODUCTION
                and not service.owner_team,
                "production_owner_required",
                PolicySeverity.BLOCKER,
                "Production service is missing owner_team.",
                "Assign an owning team before promoting this service.",
            ),
            (
                not service.version,
                "version_required",
                PolicySeverity.ERROR,
                "Service is missing a version.",
                "Publish semantic version metadata for the service.",
            ),
            (
                service.status == ServiceStatus.OFFLINE,
                "offline_invoke_blocked",
                PolicySeverity.BLOCKER,
                "Offline service cannot be invoked.",
                "Restore service health or pause its gateway route.",
            ),
        ]
        for failed, code, severity, message, suggestion in checks:
            if not failed:
                continue
            violation = await self.repository.create_policy_violation(
                data={
                    "workspace_id": service.workspace_id,
                    "service_id": service.id,
                    "policy_code": code,
                    "severity": severity,
                    "status": (
                        PolicyStatus.FAILED
                        if severity == PolicySeverity.BLOCKER
                        else PolicyStatus.WARNING
                    ),
                    "message": message,
                    "suggestion": suggestion,
                    "metadata_json": {"service": service.slug},
                }
            )
            violations.append(violation)
            await self.audit_logs.record(
                action="policy_violation_created",
                workspace_id=service.workspace_id,
                actor_id=user_id,
                target_type="policy_violation",
                target_id=violation.id,
            )
        status = PolicyStatus.PASSED if not violations else PolicyStatus.FAILED
        return {"service_id": service.id, "status": status, "results": violations}

    async def list_violations(
        self,
        *,
        user_id: str,
        workspace_id: str | None,
    ) -> list[PolicyViolation]:
        return await self.repository.list_policy_violations(
            user_id=user_id,
            workspace_id=workspace_id,
        )
