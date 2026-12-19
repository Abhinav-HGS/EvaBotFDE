from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.config import LLMRoutingPolicy, SystemConfig


class ConfigRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_config(self, key: str, environment: str) -> dict | None:
        stmt = select(SystemConfig).where(
            SystemConfig.config_key == key,
            SystemConfig.environment == environment,
            SystemConfig.deleted_at.is_(None),
        )
        row = self.db.scalar(stmt)
        return row.config_value if row else None

    def get_routing_policy(self, condition_tag: str) -> LLMRoutingPolicy | None:
        stmt = (
            select(LLMRoutingPolicy)
            .where(
                LLMRoutingPolicy.condition_tag == condition_tag,
                LLMRoutingPolicy.is_active.is_(True),
                LLMRoutingPolicy.deleted_at.is_(None),
            )
            .order_by(LLMRoutingPolicy.priority.asc())
        )
        return self.db.scalar(stmt)