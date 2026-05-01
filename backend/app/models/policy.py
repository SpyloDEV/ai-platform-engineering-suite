from sqlalchemy import JSON, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import PolicySeverity, PolicyStatus, enum_values


class PolicyViolation(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "policy_violations"

    workspace_id: Mapped[str] = mapped_column(
        ForeignKey("workspaces.id", ondelete="CASCADE"),
        index=True,
    )
    service_id: Mapped[str | None] = mapped_column(
        ForeignKey("ai_services.id", ondelete="CASCADE"),
        index=True,
    )
    policy_code: Mapped[str] = mapped_column(String(120), index=True)
    severity: Mapped[PolicySeverity] = mapped_column(
        Enum(PolicySeverity, values_callable=enum_values, native_enum=False),
        index=True,
        nullable=False,
    )
    status: Mapped[PolicyStatus] = mapped_column(
        Enum(PolicyStatus, values_callable=enum_values, native_enum=False),
        index=True,
        nullable=False,
    )
    message: Mapped[str] = mapped_column(String(500))
    suggestion: Mapped[str | None] = mapped_column(String(500))
    metadata_json: Mapped[dict] = mapped_column("metadata", JSON, default=dict)
