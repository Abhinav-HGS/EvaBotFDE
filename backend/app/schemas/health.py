from pydantic import BaseModel


class HealthChecks(BaseModel):
    database: str


class HealthCheckResponse(BaseModel):
    status: str
    environment: str
    checks: HealthChecks