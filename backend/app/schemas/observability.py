from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import LogLevel, ServiceStatus


class ObservabilityLogRead(BaseModel):
    id: str
    workspace_id: str
    service_id: str | None
    level: LogLevel
    message: str
    metadata: dict[str, Any] = Field(
        validation_alias="metadata_json",
        serialization_alias="metadata",
    )
    created_at: datetime

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class HealthEventRead(BaseModel):
    id: str
    service_id: str
    workspace_id: str
    status: ServiceStatus
    message: str
    metadata: dict[str, Any] = Field(
        validation_alias="metadata_json",
        serialization_alias="metadata",
    )
    created_at: datetime

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
