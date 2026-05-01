import asyncio
from datetime import UTC, datetime
from hashlib import sha256

from app.core.security import hash_password
from app.db.session import AsyncSessionLocal
from app.models.api_key import ApiKey
from app.models.audit_log import AuditLog
from app.models.enums import (
    ApiKeyStatus,
    IncidentSeverity,
    IncidentStatus,
    LogLevel,
    PolicySeverity,
    PolicyStatus,
    ServiceEnvironment,
    ServiceStatus,
    ServiceType,
    UserRole,
    WorkspaceRole,
)
from app.models.incident import Incident, IncidentTimelineEntry
from app.models.policy import PolicyViolation
from app.models.service import (
    AIService,
    GatewayRequestLog,
    ObservabilityLog,
    ServiceHealthEvent,
)
from app.models.user import User
from app.models.workspace import Organization, Workspace, WorkspaceMember


async def seed() -> None:
    async with AsyncSessionLocal() as session:
        user = User(
            email="platform@example.com",
            full_name="Platform Owner",
            hashed_password=hash_password("SecurePass123!"),
            role=UserRole.PLATFORM_OWNER,
        )
        session.add(user)
        await session.flush()

        organization = Organization(name="Acme AI Platform", slug="acme-ai-platform")
        session.add(organization)
        await session.flush()

        workspace = Workspace(
            organization_id=organization.id,
            name="Platform Core",
            slug="platform-core",
        )
        session.add(workspace)
        await session.flush()
        session.add(
            WorkspaceMember(
                workspace_id=workspace.id,
                user_id=user.id,
                role=WorkspaceRole.PLATFORM_OWNER,
            )
        )

        services = [
            AIService(
                workspace_id=workspace.id,
                name="invoice-agent",
                slug="invoice-agent",
                description="Classifies and extracts invoice data.",
                owner_team="Platform AI",
                service_type=ServiceType.AGENT,
                environment=ServiceEnvironment.PRODUCTION,
                status=ServiceStatus.HEALTHY,
                version="v1.4.0",
                base_url="mock://invoice-agent",
                created_by=user.id,
            ),
            AIService(
                workspace_id=workspace.id,
                name="support-agent",
                slug="support-agent",
                description="Routes support messages to internal teams.",
                owner_team="CX Engineering",
                service_type=ServiceType.CHATBOT,
                environment=ServiceEnvironment.PRODUCTION,
                status=ServiceStatus.HEALTHY,
                version="v2.0.1",
                base_url="mock://support-agent",
                created_by=user.id,
            ),
            AIService(
                workspace_id=workspace.id,
                name="document-processor",
                slug="document-processor",
                description="Normalizes uploaded PDFs and CSV files.",
                owner_team="Data Automation",
                service_type=ServiceType.DOCUMENT_PROCESSOR,
                environment=ServiceEnvironment.STAGING,
                status=ServiceStatus.DEGRADED,
                version="v2.1.2",
                base_url="mock://document-processor",
                created_by=user.id,
            ),
            AIService(
                workspace_id=workspace.id,
                name="workflow-engine",
                slug="workflow-engine",
                description="Executes multi-step AI workflows.",
                owner_team="Automation Core",
                service_type=ServiceType.WORKFLOW,
                environment=ServiceEnvironment.PRODUCTION,
                status=ServiceStatus.OFFLINE,
                version="v0.9.8",
                base_url="mock://workflow-engine",
                created_by=user.id,
            ),
        ]
        session.add_all(services)
        await session.flush()

        raw_key = "sk_live_demo_platform_suite"
        api_key = ApiKey(
            workspace_id=workspace.id,
            name="Platform SDK",
            key_hash=sha256(raw_key.encode()).hexdigest(),
            key_prefix=raw_key[:14],
            scopes=[services[0].slug, services[1].slug],
            requests_per_minute=120,
            status=ApiKeyStatus.ACTIVE,
        )
        session.add(api_key)
        await session.flush()

        for index, service in enumerate(services[:3], start=1):
            session.add(
                GatewayRequestLog(
                    service_id=service.id,
                    api_key_id=api_key.id,
                    workspace_id=workspace.id,
                    user_id=None,
                    status_code=200 if service.status != ServiceStatus.OFFLINE else 503,
                    latency_ms=80 + index * 30,
                    request_size=512,
                    response_size=1024,
                    tokens_used=300 + index * 40,
                    cost_usd=0.001 + index * 0.0004,
                )
            )
            session.add(
                ObservabilityLog(
                    workspace_id=workspace.id,
                    service_id=service.id,
                    level=(
                        LogLevel.INFO
                        if service.status == ServiceStatus.HEALTHY
                        else LogLevel.WARNING
                    ),
                    message=f"Gateway telemetry received for {service.slug}",
                    metadata_json={"latency_ms": 80 + index * 30},
                )
            )
            session.add(
                ServiceHealthEvent(
                    workspace_id=workspace.id,
                    service_id=service.id,
                    status=service.status,
                    message=f"{service.slug} health is {service.status}",
                    metadata_json={"source": "seed"},
                )
            )

        violation = PolicyViolation(
            workspace_id=workspace.id,
            service_id=services[-1].id,
            policy_code="offline_invoke_blocked",
            severity=PolicySeverity.BLOCKER,
            status=PolicyStatus.FAILED,
            message="Offline service cannot be invoked through the gateway.",
            suggestion="Restore service health or disable the route.",
            metadata_json={"service": services[-1].slug},
        )
        session.add(violation)

        incident = Incident(
            workspace_id=workspace.id,
            service_id=services[-1].id,
            title="workflow-engine offline",
            severity=IncidentSeverity.HIGH,
            status=IncidentStatus.INVESTIGATING,
            started_at=datetime.now(UTC),
        )
        session.add(incident)
        await session.flush()
        session.add(
            IncidentTimelineEntry(
                incident_id=incident.id,
                actor_id=user.id,
                message="Initial investigation started by platform owner.",
            )
        )

        for action, target_type, target_id in [
            ("user_registered", "user", user.id),
            ("workspace_created", "workspace", workspace.id),
            ("service_created", "ai_service", services[0].id),
            ("api_key_created", "api_key", api_key.id),
            ("policy_violation_created", "policy_violation", violation.id),
        ]:
            session.add(
                AuditLog(
                    workspace_id=workspace.id,
                    actor_id=user.id,
                    action=action,
                    target_type=target_type,
                    target_id=target_id,
                    metadata_json={},
                )
            )

        await session.commit()
        print("Seeded demo account platform@example.com / SecurePass123!")
        print(f"Demo gateway key: {raw_key}")


if __name__ == "__main__":
    asyncio.run(seed())
