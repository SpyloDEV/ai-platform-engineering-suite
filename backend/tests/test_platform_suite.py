from collections.abc import Awaitable, Callable
from typing import Any

from httpx import AsyncClient

from tests.conftest import create_api_key, create_service


async def test_service_registry_crud(
    client: AsyncClient,
    auth_headers: dict[str, str],
    create_workspace: Callable[..., Awaitable[dict[str, Any]]],
) -> None:
    workspace = await create_workspace()
    service = await create_service(client, auth_headers, workspace["id"])

    list_response = await client.get(
        "/api/v1/services",
        headers=auth_headers,
        params={"workspace_id": workspace["id"]},
    )
    assert list_response.status_code == 200
    assert list_response.json()[0]["slug"] == "invoice-agent"

    update_response = await client.patch(
        f"/api/v1/services/{service['id']}",
        headers=auth_headers,
        json={"status": "degraded", "version": "v1.4.1"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["status"] == "degraded"

    health_response = await client.get(
        f"/api/v1/services/{service['id']}/health",
        headers=auth_headers,
    )
    assert health_response.status_code == 200
    assert health_response.json()["latency_ms"] == 940


async def test_api_key_gateway_invocation_and_usage(
    client: AsyncClient,
    auth_headers: dict[str, str],
    create_workspace: Callable[..., Awaitable[dict[str, Any]]],
) -> None:
    workspace = await create_workspace()
    service = await create_service(client, auth_headers, workspace["id"])
    key_response = await create_api_key(
        client,
        auth_headers,
        workspace["id"],
        scopes=[service["slug"]],
    )

    invoke_response = await client.post(
        f"/api/v1/gateway/{service['slug']}/invoke",
        headers={"X-API-Key": key_response["api_key"]},
        json={"input": {"prompt": "Classify invoice"}, "metadata": {"env": "test"}},
    )
    assert invoke_response.status_code == 200, invoke_response.text
    assert invoke_response.json()["tokens_used"] > 0

    usage_response = await client.get(
        "/api/v1/gateway/usage",
        headers=auth_headers,
        params={"workspace_id": workspace["id"]},
    )
    assert usage_response.status_code == 200
    assert usage_response.json()["total_requests"] == 1


async def test_rate_limit_blocks_gateway_requests(
    client: AsyncClient,
    auth_headers: dict[str, str],
    create_workspace: Callable[..., Awaitable[dict[str, Any]]],
) -> None:
    workspace = await create_workspace()
    service = await create_service(
        client, auth_headers, workspace["id"], name="Support Agent"
    )
    key_response = await create_api_key(
        client,
        auth_headers,
        workspace["id"],
        scopes=[service["slug"]],
        requests_per_minute=1,
    )

    first = await client.post(
        f"/api/v1/gateway/{service['slug']}/invoke",
        headers={"X-API-Key": key_response["api_key"]},
        json={"input": {"message": "hello"}},
    )
    second = await client.post(
        f"/api/v1/gateway/{service['slug']}/invoke",
        headers={"X-API-Key": key_response["api_key"]},
        json={"input": {"message": "again"}},
    )
    assert first.status_code == 200
    assert second.status_code == 403


async def test_policy_evaluation_creates_violation(
    client: AsyncClient,
    auth_headers: dict[str, str],
    create_workspace: Callable[..., Awaitable[dict[str, Any]]],
) -> None:
    workspace = await create_workspace()
    service = await create_service(
        client,
        auth_headers,
        workspace["id"],
        name="Workflow Engine",
        owner_team=None,
        version=None,
    )

    response = await client.post(
        f"/api/v1/governance/evaluate/{service['id']}",
        headers=auth_headers,
    )
    assert response.status_code == 200, response.text
    assert response.json()["status"] == "failed"
    assert len(response.json()["results"]) == 2


async def test_analytics_audit_and_observability(
    client: AsyncClient,
    auth_headers: dict[str, str],
    create_workspace: Callable[..., Awaitable[dict[str, Any]]],
) -> None:
    workspace = await create_workspace()
    service = await create_service(
        client, auth_headers, workspace["id"], name="Document Processor"
    )
    key_response = await create_api_key(
        client, auth_headers, workspace["id"], scopes=[service["slug"]]
    )
    await client.post(
        f"/api/v1/gateway/{service['slug']}/invoke",
        headers={"X-API-Key": key_response["api_key"]},
        json={"input": {"document": "invoice"}},
    )

    analytics = await client.get(
        "/api/v1/analytics/overview",
        headers=auth_headers,
        params={"workspace_id": workspace["id"]},
    )
    assert analytics.status_code == 200
    assert analytics.json()["total_requests"] == 1

    logs = await client.get(
        "/api/v1/observability/logs",
        headers=auth_headers,
        params={"workspace_id": workspace["id"]},
    )
    assert logs.status_code == 200
    assert logs.json()[0]["message"].startswith("Gateway invoked")

    audit = await client.get(
        "/api/v1/audit-logs",
        headers=auth_headers,
        params={"workspace_id": workspace["id"]},
    )
    assert audit.status_code == 200
    assert "service_created" in {item["action"] for item in audit.json()}


async def test_incident_crud_and_timeline(
    client: AsyncClient,
    auth_headers: dict[str, str],
    create_workspace: Callable[..., Awaitable[dict[str, Any]]],
) -> None:
    workspace = await create_workspace()
    service = await create_service(
        client, auth_headers, workspace["id"], name="Workflow Engine"
    )

    create_response = await client.post(
        "/api/v1/incidents",
        headers=auth_headers,
        json={
            "workspace_id": workspace["id"],
            "service_id": service["id"],
            "title": "Elevated gateway latency",
            "severity": "high",
        },
    )
    assert create_response.status_code == 201, create_response.text
    incident = create_response.json()

    timeline_response = await client.post(
        f"/api/v1/incidents/{incident['id']}/timeline",
        headers=auth_headers,
        json={"message": "Latency traced to mock upstream saturation."},
    )
    assert timeline_response.status_code == 201

    update_response = await client.patch(
        f"/api/v1/incidents/{incident['id']}",
        headers=auth_headers,
        json={"status": "resolved"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["resolved_at"] is not None
