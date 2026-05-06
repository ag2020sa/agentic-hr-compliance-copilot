# Demo Artifacts

Generated at: `2026-05-06T12:38:01.268368+00:00`

Base URL: `http://localhost:8001`

Tenant ID: `demo-run-1778071081`

## Scenario Summary

| Scenario | Signal |
|---|---|
| Annual leave | `low` risk, `completed` status, `2` citations |
| Termination approval | `approval_pending` to `approved` |
| Feedback | `1` feedback item, `5.0` average rating |
| Audit | `3` audit events |
| Evaluation | `5/5` passed, score `1.0` |

## PostgreSQL Counts

```text
cases | audit_events | notifications 
-------+--------------+---------------
    61 |          109 |            93
(1 row)
```

## Docker Services

```text
NAME                  IMAGE                               COMMAND                  SERVICE    CREATED          STATUS                 PORTS
agentic_hr_api        01-agentichrcompliancecopilot-api   "uvicorn app.main:ap…"   api        12 seconds ago   Up 10 seconds          0.0.0.0:8001->8000/tcp, [::]:8001->8000/tcp
agentic_hr_postgres   postgres:16-alpine                  "docker-entrypoint.s…"   postgres   2 hours ago      Up 2 hours (healthy)   0.0.0.0:5432->5432/tcp, [::]:5432->5432/tcp
agentic_hr_qdrant     qdrant/qdrant:v1.9.2                "./entrypoint.sh"        qdrant     2 hours ago      Up 2 hours             0.0.0.0:6335->6333/tcp, [::]:6335->6333/tcp, 0.0.0.0:6336->6334/tcp, [::]:6336->6334/tcp
agentic_hr_redis      redis:7-alpine                      "docker-entrypoint.s…"   redis      2 hours ago      Up 2 hours             0.0.0.0:6380->6379/tcp, [::]:6380->6379/tcp
```

## Files

- `demo_output.json`: full demo runner output.
- `postgres_counts.txt`: persisted row counts from PostgreSQL.
- `docker_services.txt`: Docker Compose service status.
- `demo_report.html`: browser-friendly demo summary.
- `screenshots/demo_report.png`: screenshot of the demo summary.
- `screenshots/swagger_docs.png`: screenshot of the FastAPI Swagger docs.
