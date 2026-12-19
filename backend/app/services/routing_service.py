from sqlalchemy.orm import Session

from app.repositories.config_repo import ConfigRepository

DEFAULT_ROUTE = {"model": "gpt-4o-mini", "max_tokens": 512, "temperature": 0.2}


class RoutingService:
    """Selects model + token budget from DB policies with safe fallback."""

    def __init__(self, db: Session):
        self.repo = ConfigRepository(db)

    def resolve_route(self, condition_tag: str) -> dict:
        policy = self.repo.get_routing_policy(condition_tag)
        if not policy:
            return DEFAULT_ROUTE
        return {
            "model": policy.primary_model,
            "fallback_model": policy.fallback_model,
            "max_tokens": policy.max_tokens,
            "temperature": float(policy.temperature),
        }