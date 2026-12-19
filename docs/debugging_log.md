# EVABOT — Week 1 Debugging Log

This log documents real defects encountered and resolved while building the Week 1 engineering baseline.

---

## Incident 01: `ModuleNotFoundError: No module named 'backend'` on Alembic Startup

- **Date:** 2026-12-19
- **Component:** `backend/alembic/env.py`, `backend/app/core/database.py`, `backend/app/models/config.py`
- **Severity:** Blocker (prevented DB migrations and API startup)

### Symptom
Starting `evabot_api` failed during `alembic upgrade head` with:
```text
File "/app/alembic/env.py", line 7, in <module>
  from app.core.database import Base
File "/app/app/core/database.py", line 6, in <module>
  from backend.app.core.config import settings
ModuleNotFoundError: No module named 'backend'
```

### Root Cause
After restructuring the repo into a `backend/` monorepo layout, IDE auto-refactoring prefixed two imports with `backend.`. Because Docker mounts `./backend` directly as `/app`, `app` is the top-level package inside the container—not `backend`.

### Fix
Reverted the auto-rewritten imports in `backend/app/core/database.py` and `backend/app/models/config.py` back to `from app...`.

### Verification & Prevention
- Audited the codebase with `grep -rn "backend\.app" backend/` to confirm zero remaining bad imports.
- Configured `pythonpath = ["."]` in `backend/pyproject.toml` and `prepend_sys_path = .` in `backend/alembic.ini`.
- Restarted the container and verified `alembic upgrade head` and `pytest -v` passed.

---

## Incident 02: Container Entrypoint `permission denied` on Bind Mount

- **Date:** 2026-12-19
- **Component:** `backend/Dockerfile`, `backend/scripts/entrypoint.sh`, `docker-compose.yml`
- **Severity:** Blocker (container exited immediately on boot)

### Symptom
```text
OCI runtime create failed: runc create failed: unable to start container process:
error during container init: exec: "/app/scripts/entrypoint.sh": permission denied
```

### Root Cause
Although `Dockerfile` ran `chmod +x /app/scripts/entrypoint.sh` during image build, the runtime bind mount (`./backend:/app`) overwrote `/app` with host files lacking the executable bit.

### Fix
Updated `backend/Dockerfile` to invoke `sh` explicitly and ensured `LF` line endings on `entrypoint.sh`:
```dockerfile
ENTRYPOINT ["sh", "/app/scripts/entrypoint.sh"]
```

### Verification
Rebuilt with `docker compose up -d --build` and confirmed `evabot_api` executed migrations, seeded synthetic data, and started Uvicorn cleanly.

---

## Incident 03: Port `5432` Bind Collision on `evabot_api` Container

- **Date:** 2026-12-19
- **Component:** `docker-compose.yml`
- **Severity:** Blocker (`evabot_api` failed to start; `localhost:8000` unreachable)

### Symptom
```text
Container evabot_api Error response from daemon: ports are not available:
exposing port TCP 127.0.0.1:5432 -> 127.0.0.1:0: listen tcp4 127.0.0.1:5432: bind: address already in use
```

### Root Cause
During security hardening of `docker-compose.yml` (binding PostgreSQL to `127.0.0.1:5432`), the `ports:` mapping under the `api` service was accidentally assigned `5432` instead of `8000`, colliding with the already-running `evabot_postgres` container.

### Fix
Restored `ports: ["8000:8000"]` under `api` while keeping `ports: ["127.0.0.1:${POSTGRES_PORT:-5432}:5432"]` exclusively under `db`.

### Verification
Ran `docker compose up -d` and verified both containers started cleanly and `curl -i http://localhost:8000/health` returned `200 OK`.
