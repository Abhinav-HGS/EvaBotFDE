# EVABOT — Week 1 Technical Decisions & Verification Evidence

## 1. Architecture Diagram

```mermaid
flowchart LR
    Client[Client / Curl / Swagger] -->|X-Request-ID + X-Employee-Code| MW[FastAPI Middleware<br/>UUID Sanitization & JSON Logging]
    MW --> API[API Layer<br/>/health & /me/profile]
    API --> SVC[Service Layer<br/>ProfileService & RoutingService]
    SVC --> REPO[Repository Layer<br/>SQLAlchemy 2.0]
    REPO --> DB[(PostgreSQL 16<br/>Docker: 127.0.0.1:5432)]
    Alembic[Alembic Migrations<br/>Auto-run via entrypoint.sh] -.->|Schema Only| DB
```

---

## 2. Key Technical Decisions

| Decision | Choice Made | Rationale |
| :--- | :--- | :--- |
| **Schema Management** | Alembic migrations only (no `create_all()`) | Ensures reproducible, version-controlled schema changes across dev/staging/prod. |
| **Primary Keys** | UUIDv4 instead of auto-increment integers | Prevents ID enumeration (IDOR) and avoids ID collisions for future distributed MCP calls. |
| **Soft Deletes & Auditing** | Shared `AuditMixin` + PostgreSQL partial unique indexes (`WHERE deleted_at IS NULL`) | Preserves audit history while allowing re-creation of soft-deleted emails/codes. |
| **Audit Log Immutability** | `request_audit_logs` excludes update/delete columns | Append-only logs meet enterprise compliance and security review standards. |
| **Config & Cost Control** | DB-backed `system_configs` & `llm_routing_policies` | Allows switching LLM models, token caps, and timeouts without redeploying code. |
| **Security Hardening** | Required env vars (`:?`), DB bound to `127.0.0.1`, regex-validated headers, UUID-sanitized `X-Request-ID` | Eliminates hardcoded secrets, network exposure, and log/header injection vectors. |
| **Repo Structure** | `backend/` monorepo layout | Isolates FastAPI + Alembic now so `frontend/` can be added cleanly in Phase 2. |
| **Health Endpoint (`api/v1/health.py`)** | Organized under `api/v1/` for code structure, mounted unversioned at `/health` with a live DB ping (`SELECT 1`) | Keeps operational probes (`/health`) stable across future API versions (`/api/v1`, `/api/v2`) for Docker/load-balancer healthchecks, while returning `503 Service Unavailable` if PostgreSQL is unreachable instead of masking DB failures behind a `200 OK`. |

---

## 3. Automated Test & Lint Results

```text
# Paste your actual output from:
# docker compose exec api pytest -v
# docker compose exec api ruff check .
```

![Pytest and Ruff Results](./assets/week1/pytest_results.png)

---

## 4. Live Endpoint & Database Verification

### API Contracts (`/health` and `/me/profile`)
![Health Verification](./assets/week1/health.png)
![Profile Verification](./assets/week1/profile.png)

### Docker Containers & Migrated PostgreSQL Schema
![Docker Verification](./assets/week1/docker.png) 
![DB Verification](./assets/week1/db.png)