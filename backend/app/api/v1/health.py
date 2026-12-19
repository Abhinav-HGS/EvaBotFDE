from fastapi import APIRouter, Response, status

from app.core.config import settings
from app.core.database import check_db_health
from app.schemas.health import HealthCheckResponse, HealthChecks

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthCheckResponse)
def health_check(response: Response) -> HealthCheckResponse:
    db_ok = check_db_health()
    if not db_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return HealthCheckResponse(
        status="ok" if db_ok else "degraded",
        environment=settings.app_env,
        checks=HealthChecks(database="up" if db_ok else "down"),
    )