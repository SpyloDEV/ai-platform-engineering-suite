from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import ApiKeyStatus


class ApiKeyCreate(BaseModel):
    workspace_id: str
    name: str = Field(min_length=1, max_length=180)
    scopes: list[str] = Field(default_factory=list)
    requests_per_minute: int = Field(default=60, ge=1, le=10000)


class ApiKeyRead(BaseModel):
    id: str
    workspace_id: str
    name: str
    key_prefix: str
    scopes: list[str]
    requests_per_minute: int
    status: ApiKeyStatus
    last_used_at: datetime | None
    revoked_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ApiKeyCreateResponse(BaseModel):
    api_key: str
    record: ApiKeyRead
