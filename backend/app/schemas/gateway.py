from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class GatewayInvokeRequest(BaseModel):
    input: dict[str, Any] = Field(default_factory=dict)
    metadata: dict[str, Any] = Field(default_factory=dict)


class GatewayInvokeResponse(BaseModel):
    service_slug: str
    request_id: str
    status_code: int
    latency_ms: int
    tokens_used: int
    cost_usd: float
    output: dict[str, Any]


class GatewayRequestLogRead(BaseModel):
    id: str
    service_id: str
    api_key_id: str | None
    workspace_id: str
    user_id: str | None
    status_code: int
    latency_ms: int
    request_size: int
    response_size: int
    tokens_used: int
    cost_usd: float
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class GatewayUsageRead(BaseModel):
    total_requests: int
    total_tokens: int
    total_cost_usd: float
    average_latency_ms: float | None
