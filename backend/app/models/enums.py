from enum import StrEnum


def enum_values(enum_cls):
    return [item.value for item in enum_cls]


class WorkspaceRole(StrEnum):
    PLATFORM_OWNER = "platform_owner"
    ADMIN = "admin"
    DEVELOPER = "developer"
    VIEWER = "viewer"
    OWNER = "owner"
    MEMBER = "member"


class UserRole(StrEnum):
    PLATFORM_OWNER = "platform_owner"
    ADMIN = "admin"
    DEVELOPER = "developer"
    VIEWER = "viewer"


class AgentStatus(StrEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class DocumentStatus(StrEnum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class WorkflowStatus(StrEnum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"


class ExecutionStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ApiKeyStatus(StrEnum):
    ACTIVE = "active"
    REVOKED = "revoked"


class LogLevel(StrEnum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class ServiceType(StrEnum):
    AGENT = "agent"
    WORKFLOW = "workflow"
    DOCUMENT_PROCESSOR = "document_processor"
    CHATBOT = "chatbot"
    API = "api"


class ServiceEnvironment(StrEnum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class ServiceStatus(StrEnum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    OFFLINE = "offline"


class PolicySeverity(StrEnum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    BLOCKER = "blocker"


class PolicyStatus(StrEnum):
    PASSED = "passed"
    WARNING = "warning"
    FAILED = "failed"


class IncidentSeverity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class IncidentStatus(StrEnum):
    OPEN = "open"
    INVESTIGATING = "investigating"
    RESOLVED = "resolved"
