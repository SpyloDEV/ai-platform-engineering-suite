from pydantic import BaseModel


class AnalyticsOverview(BaseModel):
    total_services: int
    total_requests: int
    total_cost_usd: float
    average_latency_ms: float | None
    error_rate: float


class UsageTimelinePoint(BaseModel):
    date: str
    requests: int


class CostBreakdown(BaseModel):
    workspace_id: str
    total_cost_usd: float
    currency: str = "USD"


class LatencyOverview(BaseModel):
    average_latency_ms: float | None
    p95_latency_ms: float | None


class ErrorOverview(BaseModel):
    error_rate: float
    failed_requests: int
