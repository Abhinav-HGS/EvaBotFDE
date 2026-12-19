import time
import uuid

from fastapi import FastAPI, Request

from app.api.v1 import health, profile
from app.core.exceptions import register_exception_handlers
from app.core.logging import logger, trace_id_ctx

app = FastAPI(title="EVABOT API", version="0.1.0")
register_exception_handlers(app)


@app.middleware("http")
async def request_context_middleware(request: Request, call_next):
    trace_id = _resolve_trace_id(request.headers.get("X-Request-ID"))
    token = trace_id_ctx.set(trace_id)
    start = time.perf_counter()
    try:
        response = await call_next(request)
        latency_ms = int((time.perf_counter() - start) * 1000)
        logger.info(
            f"{request.method} {request.url.path} status={response.status_code} latency_ms={latency_ms}"
        )
        response.headers["X-Request-ID"] = trace_id
        return response
    finally:
        trace_id_ctx.reset(token)

def _resolve_trace_id(header_value: str | None) -> str:
    if header_value:
        try:
            return str(uuid.UUID(header_value))
        except ValueError:
            pass
    return str(uuid.uuid4())


app.include_router(health.router)
app.include_router(profile.router)