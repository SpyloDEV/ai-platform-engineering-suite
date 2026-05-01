from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import PolicySeverity, PolicyStatus


class PolicyRead(BaseModel):
    code: str
    severity: PolicySeverity
    description: str


class PolicyViolationRead(BaseModel):
    id: str
    workspace_id: str
    service_id: str | None
    policy_code: str
    severity: PolicySeverity
    status: PolicyStatus
    message: str
    suggestion: str | None
    metadata: dict[str, Any] = Field(
        validation_alias="metadata_json",
        serialization_alias="metadata",
    )
    created_at: datetime

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class PolicyEvaluationResult(BaseModel):
    service_id: str
    status: PolicyStatus
    results: list[PolicyViolationRead]
