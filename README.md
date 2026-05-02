# AI Platform Engineering Suite

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Platform%20API-009688?logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-15-000000?logo=nextdotjs&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-Rate%20Limits%20%2B%20Workers-DC382D?logo=redis&logoColor=white)
![CI](https://github.com/SpyloDEV/ai-platform-engineering-suite/actions/workflows/ci.yml/badge.svg)

A lead-level internal developer platform for AI-first engineering teams. The suite gives organizations one place to register AI services, secure gateway access, manage API keys and quotas, track usage and mock cost, evaluate governance policies, stream observability events, and coordinate incidents.

This is designed like a real platform engineering product, not a tutorial CRUD app. It combines a typed FastAPI backend, SQLAlchemy 2.0 domain models, Alembic migrations, Redis-backed rate limiting, JWT and API key authentication, WebSockets, a polished Next.js dashboard, and CI that validates backend plus frontend quality.

## Why This Is Lead-Level

- Models platform primitives: organizations, workspaces, teams, AI services, keys, policies, logs, usage, and incidents
- Separates HTTP routing, service logic, repositories, schemas, and infrastructure concerns
- Implements two auth modes: JWT for users and hashed API keys for gateway traffic
- Simulates gateway enforcement: scopes, workspace access, service health, rate limits, usage logging, tokens, latency, and cost
- Adds governance and operational workflows: policy evaluation, audit logs, health events, incidents, and timeline entries
- Ships with Docker, migrations, seed data, tests, linting, and GitHub Actions

## Architecture

```mermaid
flowchart LR
  UI["Next.js Platform Dashboard"] --> API["FastAPI Platform API"]
  API --> DB["PostgreSQL"]
  API --> Redis["Redis Rate Limits"]
  API --> WS["WebSocket Events"]
  API --> Gateway["Gateway Simulation"]
  Gateway --> Logs["Request Logs + Usage"]
  Worker["Celery Worker"] --> DB
  Worker --> WS
```

Backend structure follows production boundaries:

- routes handle HTTP concerns
- services enforce product behavior and permissions
- repositories isolate data access
- models define platform state
- schemas define API contracts
- workers and WebSockets handle async/realtime paths

## Feature Overview

- Authentication: register, login, JWT access token, current user, role metadata
- Organizations and workspaces: self-service workspaces, team roles, member invitations
- AI service registry: service catalog with type, environment, health, version, owner team, and mock upstream URL
- API gateway: `POST /gateway/{service_slug}/invoke` with API key auth, scope checks, rate limits, mock upstream response, usage logs
- API keys: create, list, revoke, rotate, hashed storage, scopes, last-used tracking
- Rate limits and quotas: per-key limit and current window usage
- Usage analytics: total requests, service usage, latency, errors, token usage, mock cost
- Observability: request logs, service health events, platform logs, realtime WebSocket stream
- Governance: policy checks for ownership, versioning, broad key scope, offline services, and production controls
- Audit logs: user, workspace, service, key, policy, gateway, and rate-limit actions
- Incidents: create incidents, update status, link service, add timeline entries

## API Examples

Register and create a workspace:

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"platform@example.com","password":"SecurePass123!","full_name":"Platform Owner"}'
```

Create an AI service:

```bash
curl -X POST http://localhost:8000/api/v1/services \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "workspace_id": "<workspace-id>",
    "name": "invoice-agent",
    "description": "Classifies and extracts invoice data",
    "owner_team": "Platform AI",
    "service_type": "agent",
    "environment": "production",
    "status": "healthy",
    "version": "v1.4.0",
    "base_url": "mock://invoice-agent"
  }'
```

Create a scoped gateway key:

```bash
curl -X POST http://localhost:8000/api/v1/api-keys \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"workspace_id":"<workspace-id>","name":"Platform SDK","scopes":["invoice-agent"],"requests_per_minute":120}'
```

Invoke through the gateway:

```bash
curl -X POST http://localhost:8000/api/v1/gateway/invoice-agent/invoke \
  -H "X-API-Key: <raw-api-key>" \
  -H "Content-Type: application/json" \
  -d '{"input":{"prompt":"Classify this invoice"},"metadata":{"source":"sdk"}}'
```

Example gateway response:

```json
{
  "service_slug": "invoice-agent",
  "request_id": "7f4d...",
  "status_code": 200,
  "latency_ms": 84,
  "tokens_used": 442,
  "cost_usd": 0.0011,
  "output": {
    "service": "invoice-agent",
    "environment": "production",
    "result": "mock_upstream_response",
    "request_usage_in_window": 1
  }
}
```

Evaluate governance policies:

```bash
curl -X POST http://localhost:8000/api/v1/governance/evaluate/<service-id> \
  -H "Authorization: Bearer <token>"
```

WebSocket observability:

```ts
const socket = new WebSocket("ws://localhost:8000/api/v1/observability/ws/<workspace-id>");
socket.onmessage = (event) => console.log(JSON.parse(event.data));
```

## Frontend Pages

- `/login` and `/register`
- `/dashboard` for platform KPIs, activity, charts, and realtime events
- `/services` for the AI service registry
- `/gateway` for gateway logs and route operations
- `/api-keys` for key lifecycle and scopes
- `/usage` for usage, latency, errors, and cost
- `/observability` for logs and health events
- `/governance` for policies and violations
- `/audit-logs` for security-relevant activity
- `/incidents` for incident response workflows
- `/settings` for workspace and team controls

## Screenshots

Run the frontend and capture:

- Platform overview dashboard
- Service catalog
- Gateway logs
- Governance violations
- Incident board

## Local Setup

```bash
cp .env.example .env
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload
```

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

OpenAPI docs: `http://localhost:8000/docs`

## Docker Setup

```bash
cp .env.example .env
docker compose up --build
```

Services:

- Frontend: `http://localhost:3000`
- Backend API: `http://localhost:8000`
- OpenAPI docs: `http://localhost:8000/docs`
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`

## Demo Data

```bash
cd backend
python scripts/seed_demo.py
```

Demo credentials:

- Email: `platform@example.com`
- Password: `SecurePass123!`

The seed script also prints a demo gateway API key.

## Tests

```bash
make test
make lint
```

Backend:

```bash
cd backend
ruff check .
black --check .
pytest
```

Frontend:

```bash
cd frontend
npm install
npm run lint
npm run typecheck
npm run build
```

## Folder Structure

```text
backend/
  app/
    api/routes/        FastAPI route modules
    core/              config, security, logging, rate limiting
    db/                SQLAlchemy engine and base
    models/            organizations, services, keys, logs, policies, incidents
    repositories/      data access layer
    schemas/           Pydantic request/response contracts
    services/          platform behavior and permission checks
    workers/           Celery app and task entrypoints
    websockets/        realtime event connection manager
  alembic/             migrations
  tests/               pytest coverage

frontend/
  app/                 Next.js app router pages
  components/          layout, dashboard, charts, forms, tables, UI
  hooks/               TanStack Query hooks
  lib/                 API, auth, websocket, utilities
  types/               shared frontend types
```

## Platform Engineering Skills Demonstrated

- Internal developer platform architecture
- Multi-tenant workspace modeling
- AI service catalog design
- Gateway enforcement and request telemetry
- Secure API key lifecycle with hashed secrets
- Rate limiting and quota visibility
- Governance policy evaluation
- Observability and auditability
- Incident management workflows
- Fullstack TypeScript/Python delivery with CI

<!-- lead-level-notes:start -->

## Lead-Level Architecture Notes

### Problem

AI-first companies need internal governance around services, API keys, usage, cost, policy checks, incidents, and observability. Without a platform layer, every team reinvents access control and monitoring for its own AI service.

### Solution

The suite provides a service registry, gateway simulation, API keys, rate limits, usage/cost analytics, observability, governance checks, audit logs, incidents, and admin dashboards. It demonstrates an internal developer platform pattern rather than a single product feature.

### Architecture Overview

This is a portfolio/simulation project, but it is structured around the same boundaries a production team would care about:

- Frontend/client: Next.js frontend.
- Backend API: FastAPI routes stay thin and delegate business rules to services.
- Database: PostgreSQL is the source of truth for relational state, ownership, and auditability.
- Redis: Used where the project needs queues, Pub/Sub, cache-ready paths, or rate-limit-ready primitives.
- Background jobs: The current suite uses lightweight background hooks for platform tasks. Heavy usage aggregation would move to scheduled workers or streaming jobs.
- Integrations: Mock providers are kept behind service boundaries so real vendors can be added without changing API contracts.
- Runtime flow: Requests validate identity and tenant access first, then call services that persist state, emit logs, and enqueue async work when needed.

Key components:

- Next.js enterprise dashboard
- FastAPI platform API
- PostgreSQL for services, keys, usage, incidents, policies, and audit logs
- Redis for rate limiting and realtime coordination
- Gateway simulation with mock upstream responses
- WebSockets for observability streams

### Mermaid Diagrams

#### System Overview

```mermaid
flowchart LR
  Frontend[Next.js dashboard] --> API[FastAPI backend]
  SDK[SDKs or integrations] --> API
  API --> DB[(PostgreSQL)]
  API --> Redis[(Redis)]
  API --> Logs[Audit and execution logs]
  Redis --> Async[Workers or realtime consumers]
  Async --> DB
  API --> Mock[Mock external integrations]
```

#### Gateway Invocation Flow

```mermaid
sequenceDiagram
  participant Client
  participant Gateway as FastAPI gateway
  participant Redis
  participant Policy
  participant DB as PostgreSQL
  participant Mock as Mock service
  Client->>Gateway: POST /gateway/{service}/invoke
  Gateway->>DB: Verify hashed API key and service scope
  Gateway->>Redis: Apply rate limit
  Gateway->>Policy: Evaluate service health and governance rules
  Gateway->>Mock: Simulate upstream invocation
  Gateway->>DB: Store usage, latency, cost, and audit data
  Gateway->>Client: Return mock response
```

### Lead-Level Engineering Decisions

- FastAPI keeps the API surface explicit, typed, and easy to document through OpenAPI.
- PostgreSQL is used for durable relational state because the core domain depends on ownership, filtering, constraints, and audit history.
- Service and repository layers keep route handlers small and make permission checks, workflows, and business rules easier to test.
- Redis is used for lightweight async coordination, Pub/Sub, cache-ready access patterns, or rate limiting depending on the product shape.
- Pydantic schemas define clear input/output contracts and avoid leaking ORM details into HTTP responses.
- Docker Compose keeps the local runtime close to a real deployment without hiding the moving parts.
- The project would need Kafka or another event stream when message volume, replay, ordering, or cross-service consumers outgrow Redis queues or Pub/Sub.
- Kubernetes would make sense once multiple API/worker replicas, autoscaling, secrets management, and rollout strategy become operational concerns.
- Object storage becomes necessary when user-uploaded files, exports, or artifacts should not live on local disk.

### Production Considerations

- Rate limiting should be applied to authentication, public ingestion, webhook, and API-key protected endpoints.
- Important POST endpoints should support idempotency keys when clients may retry after timeouts.
- Workers should record retry attempts, terminal failures, and enough context for support/debugging.
- Structured logging should include request IDs, actor IDs, tenant/workspace IDs, and resource IDs where safe.
- Health checks should distinguish process health from dependency readiness for database, Redis, and workers.
- Error responses should stay consistent and avoid leaking internal exception details.
- Pagination and filtering should be mandatory for list endpoints that can grow with customer usage.
- Validation should happen at the API boundary and again inside domain services for sensitive state transitions.
- Audit logs should be append-only from the application's point of view and easy to filter by actor/action/resource.

### Security Considerations

- JWT secrets and database credentials belong in environment variables or a secret manager, never in source code.
- Passwords should be hashed with a slow password hashing algorithm and never logged.
- API keys should be shown only once, stored hashed, scoped to the smallest useful surface, and revocable.
- RBAC or workspace membership checks should happen before returning or mutating tenant-owned resources.
- Tenant/workspace isolation should be tested with explicit cross-tenant access attempts.
- Input validation should cover request bodies, path parameters, uploaded files, and integration payloads.
- Safe defaults matter: deny by default, keep production actions stricter, and prefer explicit allow lists.
- The most important security boundary in this project is API key hashing, workspace access, rate limits, and policy enforcement.

### Observability

- Request logs should capture method, path, status, latency, and correlation ID.
- Domain logs should capture state transitions such as queued, processing, completed, failed, revoked, or retried.
- Audit logs explain who changed what and when.
- Metrics/analytics endpoints provide a product-facing view of usage, failure rates, and operational health.
- `/health` gives a basic load balancer check; production would add dependency checks and build/version metadata.
- Error tracking can be mocked locally, but production should send exceptions to Sentry or a similar system.
- Realtime log streams, where present, are for operator feedback and should not replace persisted logs.

### Scaling Strategy

- MVP: one API instance, one PostgreSQL database, one Redis instance, and one worker process is enough to validate the product shape.
- Next step: run multiple API replicas, separate worker queues by workload, and add indexes for tenant ID, status, timestamps, and foreign keys.
- Caching: cache read-heavy reference data carefully and keep invalidation tied to writes or versioned configs.
- Queues: keep short jobs on Redis; move to Kafka, Redpanda, or a managed queue when replay, ordering, or long retention are needed.
- Database: use connection pooling, query plans, and read replicas before introducing unnecessary data stores.
- Horizontal scaling should preserve tenant isolation, idempotency, and clear ownership of background jobs.
- This system would most likely need a stronger event backbone when many teams invoking AI services through the gateway.

### Future Improvements

- Add OpenTelemetry traces for gateway invocations
- Add Prometheus/Grafana service SLO dashboards
- Move usage events to Kafka for high-volume metering
- Kubernetes manifests or Helm charts once runtime topology matters.
- OpenTelemetry traces across API, workers, database calls, and external integrations.
- Sentry or another error tracker for production exception triage.
- Prometheus and Grafana dashboards for latency, queue depth, throughput, and failure rates.
- More contract and integration tests around permission boundaries and failure paths.

<!-- lead-level-notes:end -->
