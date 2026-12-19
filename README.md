# EVABOT — Employee Profile & Policy API (Phase 1 / Week 1)

EVABOT is an enterprise assistant backend designed to connect to MCP (Model Context Protocol) servers, enforce company policies, and execute auditable data submissions.

This Week 1 increment establishes the engineering baseline: a containerized FastAPI skeleton (`/health`, `/me/profile`), migration-only PostgreSQL schema, strict Pydantic contracts, security hardening, structured observability, automated tests, and source-control discipline.

---

## Architecture & Engineering Highlights

- **Config-Driven Design:** Dynamic settings (`system_configs`) and model/token routing rules (`llm_routing_policies`) are stored in PostgreSQL so behavior and LLM cost tiers can be updated without code redeployment.
- **Auditability & Soft Deletes:** Mutable business tables inherit `AuditMixin` (`created_at`, `created_by`, `updated_at`, `updated_by`, `deleted_at`, `deleted_by`) with PostgreSQL partial unique indexes (`WHERE deleted_at IS NULL`).
- **Immutable Audit Logs:** `request_audit_logs` is append-only and tracks `trace_id`, latency, and future MCP tool calls and token usage.
- **Security & Data Handling:**
  - Zero hardcoded credentials; `DATABASE_URL` and `POSTGRES_PASSWORD` are strictly required via `.env` (untracked in Git).
  - PostgreSQL is bound to `127.0.0.1` only.
  - UUIDv4 primary keys prevent ID enumeration.
  - Strict Pydantic `response_model` contracts prevent internal audit fields from leaking.
  - `X-Employee-Code` header is validated for length and character pattern (`^[A-Za-z0-9_-]+$`), and incoming `X-Request-ID` headers are sanitized as valid UUIDs.
- **Failure Handling & Observability:**
  - Every request is tagged with `X-Request-ID` and logged as structured JSON without raw PII.
  - Global exception handlers return a consistent `ErrorResponse` (`error_code`, `message`, `trace_id`) and catch unhandled `500` errors without leaking stack traces.
  - `GET /health` performs a live DB ping and returns `503 Service Unavailable` when degraded.

---

## Repository Structure

```text
evabot/
├── backend/
│   ├── app/
│   │   ├── main.py                # App factory, X-Request-ID middleware, routers
│   │   ├── core/                  # Settings, DB engine, AuditMixin, JSON logging, error handlers
│   │   ├── api/                   # Dependency injection & v1 endpoints (/health, /me/profile)
│   │   ├── schemas/               # Pydantic contracts (Profile, Health, Pagination, Errors)
│   │   ├── models/                # SQLAlchemy 2.0 ORM models
│   │   ├── repositories/          # Pure database queries
│   │   └── services/              # Business logic & LLM routing policy resolver
│   ├── alembic/                   # Migration-only schema management
│   ├── scripts/                   # Startup entrypoint & idempotent dev seed script
│   ├── tests/                     # Pytest integration & contract tests
│   ├── pyproject.toml             # Dependencies, Ruff, Pytest config
│   └── Dockerfile
├── docs/
│   └── debugging_log.md           # Recorded Week 1 debugging exercises
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

---

## Quick Start (Docker)

1. **Configure environment:**
   ```bash
   cp .env.example .env
   ```
   Ensure `POSTGRES_PASSWORD` and `DATABASE_URL` are set in `.env`.

2. **Build and start PostgreSQL + FastAPI:**
   ```bash
   docker compose up -d --build
   ```
   On startup, `scripts/entrypoint.sh` automatically runs `alembic upgrade head`, executes the idempotent dev seed script (`scripts/seed_dev.py`), and boots Uvicorn on port `8000`.

3. **Verify the API:**
   ```bash
   # Health check (app + live DB ping)
   curl -i http://localhost:8000/health

   # Synthetic employee profile
   curl -i -H "X-Employee-Code: EMP-002" http://localhost:8000/me/profile
   ```
   Interactive OpenAPI documentation is available at `http://localhost:8000/docs`.

---

## Testing & Code Quality

```bash
# Run test suite
docker compose exec api pytest -v

# Run Ruff linter
docker compose exec api ruff check .
```

---

## Branching & Review Workflow

- `main` is protected; all work is merged via short-lived feature and fix branches (`chore/repo-baseline`, `feat/db-foundation`, `feat/api-skeleton`, `fix/debugging-exercise`).
- Each pull request documents the change scope, verification commands, and passing `pytest` output.

> **Technical Decisions, Architecture Diagram & Test Evidence:** See [`docs/evidence.md`](docs/week1/evidence.md).