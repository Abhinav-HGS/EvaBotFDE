import uuid
from decimal import Decimal

from sqlalchemy import Boolean, Index, Integer, Numeric, String, Text, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.core.base import AuditMixin


class SystemConfig(AuditMixin, Base):
    __tablename__ = "system_configs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    config_key: Mapped[str] = mapped_column(String(100), nullable=False)
    config_value: Mapped[dict] = mapped_column(JSONB, nullable=False)
    environment: Mapped[str] = mapped_column(
        String(32), nullable=False, server_default="dev"
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False, server_default="1")
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    __table_args__ = (
        Index(
            "uq_system_configs_key_env_active",
            "config_key",
            "environment",
            unique=True,
            postgresql_where=text("deleted_at IS NULL"),
        ),
    )


class LLMRoutingPolicy(AuditMixin, Base):
    __tablename__ = "llm_routing_policies"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    policy_name: Mapped[str] = mapped_column(String(100), nullable=False)
    condition_tag: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    primary_model: Mapped[str] = mapped_column(String(100), nullable=False)
    fallback_model: Mapped[str | None] = mapped_column(String(100), nullable=True)
    max_tokens: Mapped[int] = mapped_column(Integer, nullable=False)
    temperature: Mapped[Decimal] = mapped_column(
        Numeric(3, 2), nullable=False, server_default="0.20"
    )
    priority: Mapped[int] = mapped_column(Integer, nullable=False, server_default="100")
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("true")
    )

    __table_args__ = (
        Index(
            "uq_llm_routing_policy_name_active",
            "policy_name",
            unique=True,
            postgresql_where=text("deleted_at IS NULL"),
        ),
    )