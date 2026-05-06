# Deployment Guide

This project is portfolio-ready as a local Docker-backed product demo. The recommended deployment shape is:

- FastAPI backend behind a managed container service.
- PostgreSQL as the persistent case, audit, and notification store.
- Static frontend dashboard served from any static hosting layer.
- Redis and Qdrant kept available for the enterprise architecture path, even though the current MVP does not require live vector retrieval.

## Local Production-Like Run

Start the API stack:

```bash
make docker-smoke
```

Serve the dashboard:

```bash
make frontend
```

Open:

```text
http://localhost:5173
```

The API runs at:

```text
http://localhost:8001
```

## Verification Gate

Before sharing or deploying:

```bash
make portfolio-check
```

This runs backend tests, compile checks, golden evaluation, Docker PostgreSQL smoke, Playwright dashboard E2E, API demo artifacts, API screenshots, and frontend demo screenshots.

## Backend Runtime

Container entrypoint:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Required production-like environment:

```bash
APP_STORAGE_BACKEND=postgres
DATABASE_URL=postgresql://agentic_hr:agentic_hr_demo@postgres:5432/agentic_hr
```

Health check:

```text
GET /health
```

## Frontend Runtime

The dashboard is static:

```text
frontend_mock/index.html
frontend_mock/styles.css
frontend_mock/app.js
```

For a deployed preview, host the `frontend_mock/` directory as static files and point the dashboard API field to the deployed backend URL.

If the deployed backend origin differs from local development, update the CORS allowlist in `backend/app/main.py`.

## Data And Persistence

PostgreSQL schema:

```text
backend/db/schema.sql
```

The API startup hook initializes the schema when `APP_STORAGE_BACKEND=postgres`.

Tenant isolation is enforced at API access time using `tenant_id`. The dashboard defaults to:

```text
frontend-demo-company
```

## Portfolio Artifacts

Generated artifacts:

```bash
make portfolio-check
```

Important outputs:

```text
docs/demo_artifacts/demo_report.html
docs/demo_artifacts/demo_output.json
docs/demo_artifacts/screenshots/demo_report.png
docs/demo_artifacts/screenshots/swagger_docs.png
docs/demo_artifacts/screenshots/frontend_workspace_demo.png
docs/demo_artifacts/screenshots/frontend_audit_demo.png
docs/demo_artifacts/screenshots/frontend_ops_demo.png
docs/demo_artifacts/frontend_demo_artifacts.json
```

## Operational Notes

- Keep the blueprint image as the canonical architecture visual: `architecture/agentic_hr_compliance_copilot_blueprint_v5.png`.
- Do not present the system as legal advice. It is a compliance workflow support demo with human approval and audit controls.
- For public deployment, configure stricter CORS, managed secrets, HTTPS, database backups, and tenant authentication.
- For an enterprise extension, replace keyword retrieval with real Qdrant vector retrieval and add an authentication provider.
