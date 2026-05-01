from sqlalchemy import JSON, Enum, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import (
    LogLevel,
    ServiceEnvironment,
    ServiceStatus,
    ServiceType,
    enum_values,
)


class AIService(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "ai_services"

    workspace_id: Mapped[str] = mapped_column(
        ForeignKey("workspaces.id", ondelete="CASCADE"),
        index=True,
    )
    name: Mapped[str] = mapped_column(String(180), index=True)
    slug: Mapped[str] = mapped_column(String(180), unique=True, index=True)
    description: Mapped[str | None] = mapped_column(Text)
    owner_team: Mapped[str | None] = mapped_column(String(180), index=True)
    service_type: Mapped[ServiceType] = mapped_column(
        Enum(ServiceType, values_callable=enum_values, native_enum=False),
        index=True,
        nullable=False,
    )
    environment: Mapped[ServiceEnvironment] = mapped_column(
        Enum(ServiceEnvironment, values_callable=enum_values, native_enum=False),
        default=ServiceEnvironment.DEVELOPMENT,
        index=True,
        nullable=False,
    )
    status: Mapped[ServiceStatus] = mapped_column(
        Enum(ServiceStatus, values_callable=enum_values, native_enum=False),
        default=ServiceStatus.HEALTHY,
        index=True,
        nullable=False,
    )
    version: Mapped[str | None] = mapped_column(String(80))
    base_url: Mapped[str | None] = mapped_column(String(500))
    created_by: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))


class GatewayRequestLog(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "gateway_request_logs"

    service_id: Mapped[str] = mapped_column(
        ForeignKey("ai_services.id", ondelete="CASCADE"),
        index=True,
    )
    api_key_id: Mapped[str | None] = mapped_column(
        ForeignKey("api_keys.id", ondelete="SET NULL"),
        index=True,
    )
    workspace_id: Mapped[str] = mapped_column(
        ForeignKey("workspaces.id", ondelete="CASCADE"),
        index=True,
    )
    user_id: Mapped[str | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL")
    )
    status_code: Mapped[int] = mapped_column(Integer, index=True)
    latency_ms: Mapped[int] = mapped_column(Integer)
    request_size: Mapped[int] = mapped_column(Integer)
    response_size: Mapped[int] = mapped_column(Integer)
    tokens_used: Mapped[int] = mapped_column(Integer)
    cost_usd: Mapped[float] = mapped_column(Numeric(10, 6))


class ServiceHealthEvent(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "service_health_events"

    service_id: Mapped[str] = mapped_column(
        ForeignKey("ai_services.id", ondelete="CASCADE"),
        index=True,
    )
    workspace_id: Mapped[str] = mapped_column(
        ForeignKey("workspaces.id", ondelete="CASCADE"),
        index=True,
    )
    status: Mapped[ServiceStatus] = mapped_column(
        Enum(ServiceStatus, values_callable=enum_values, native_enum=False),
        index=True,
        nullable=False,
    )
    message: Mapped[str] = mapped_column(String(500))
    metadata_json: Mapped[dict] = mapped_column("metadata", JSON, default=dict)


class ObservabilityLog(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "observability_logs"

    workspace_id: Mapped[str] = mapped_column(
        ForeignKey("workspaces.id", ondelete="CASCADE"),
        index=True,
    )
    service_id: Mapped[str | None] = mapped_column(
        ForeignKey("ai_services.id", ondelete="SET NULL"),
        index=True,
    )
    level: Mapped[LogLevel] = mapped_column(
        Enum(LogLevel, values_callable=enum_values, native_enum=False),
        default=LogLevel.INFO,
        index=True,
        nullable=False,
    )
    message: Mapped[str] = mapped_column(String(500))
    metadata_json: Mapped[dict] = mapped_column("metadata", JSON, default=dict)
