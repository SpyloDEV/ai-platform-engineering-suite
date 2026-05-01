from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import ServiceEnvironment, ServiceStatus, ServiceType


class AIServiceCreate(BaseModel):
    workspace_id: str
    name: str = Field(min_length=1, max_length=180)
    description: str | None = Field(default=None, max_length=5000)
    owner_team: str | None = Field(default=None, max_length=180)
    service_type: ServiceType
    environment: ServiceEnvironment = ServiceEnvironment.DEVELOPMENT
    status: ServiceStatus = ServiceStatus.HEALTHY
    version: str | None = Field(default=None, max_length=80)
    base_url: str | None = Field(default=None, max_length=500)


class AIServiceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=180)
    description: str | None = Field(default=None, max_length=5000)
    owner_team: str | None = Field(default=None, max_length=180)
    service_type: ServiceType | None = None
    environment: ServiceEnvironment | None = None
    status: ServiceStatus | None = None
    version: str | None = Field(default=None, max_length=80)
    base_url: str | None = Field(default=None, max_length=500)


class AIServiceRead(BaseModel):
    id: str
    workspace_id: str
    name: str
    slug: str
    description: str | None
    owner_team: str | None
    service_type: ServiceType
    environment: ServiceEnvironment
    status: ServiceStatus
    version: str | None
    base_url: str | None
    created_by: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ServiceHealthRead(BaseModel):
    service_id: str
    status: ServiceStatus
    latency_ms: int
    last_checked_at: datetime
    checks: dict[str, Any]
