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
