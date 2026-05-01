from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RateLimitRead(BaseModel):
    api_key_id: str
    requests_per_minute: int
    current_usage: int
    window_resets_at: datetime


class RateLimitUpdate(BaseModel):
    requests_per_minute: int = Field(ge=1, le=10000)


class ApiKeyUsageRead(BaseModel):
    id: str
    name: str
    key_prefix: str
    requests_per_minute: int
    last_used_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
