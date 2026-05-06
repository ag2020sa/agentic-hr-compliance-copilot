# Portfolio Submission Packet

Use this file as the final review checklist for sharing the project with a recruiter, reviewer, or technical interviewer.

## One-Line Summary

Arabic-first Agentic HR Compliance Copilot that turns regulated HR requests into source-grounded, auditable, human-approved workflows with a working dashboard, PostgreSQL persistence, Docker verification, and E2E tests.

## Primary Demo Order

1. Open the architecture blueprint:

```text
architecture/agentic_hr_compliance_copilot_blueprint_v5.png
```

2. Run the full verification:

```bash
make portfolio-check
```

3. Open the dashboard:

```bash
make frontend
```

```text
http://localhost:5173
```

4. Show the three frontend screenshots:

```text
docs/demo_artifacts/screenshots/frontend_workspace_demo.png
docs/demo_artifacts/screenshots/frontend_audit_demo.png
docs/demo_artifacts/screenshots/frontend_ops_demo.png
```

5. Show the backend/API artifacts:

```text
docs/demo_artifacts/demo_report.html
docs/demo_artifacts/screenshots/swagger_docs.png
```

## What To Emphasize

- This is not a simple chatbot. It is an eight-stage agentic workflow.
- The answer is grounded in cited HR/law sources.
- High-risk termination cases require legal approval.
- Every case has tenant isolation and audit events.
- PostgreSQL-backed persistence is smoke-tested through Docker.
- Dashboard behavior is verified with Playwright E2E.
- Demo artifacts are generated automatically for repeatable review.

## Best Files To Share

```text
README.md
docs/PROJECT_STATUS.md
docs/FINAL_HANDOFF.md
docs/DEPLOYMENT.md
docs/PRESENTATION_GUIDE.md
docs/CV_BULLETS.md
docs/demo_artifacts/demo_report.html
docs/demo_artifacts/screenshots/frontend_workspace_demo.png
docs/demo_artifacts/screenshots/frontend_audit_demo.png
docs/demo_artifacts/screenshots/frontend_ops_demo.png
```

## Verification Proof

Current passing gate:

```text
make portfolio-check
```

Expected result:

```text
Backend tests: 27 passed
Golden evaluation: 5/5
Playwright E2E: 2 passed
Docker PostgreSQL smoke: ok
API and frontend demo screenshots generated
```

## Suggested CV Line

Built an Arabic-first Agentic HR Compliance Copilot with FastAPI, PostgreSQL, Docker Compose, audit trails, RBAC/tenant isolation, human approval workflows, Playwright-tested dashboard, and automated portfolio demo artifacts.

## Remaining Optional Polish

- Record the 2-3 minute video using `docs/video/VIDEO_SCRIPT_AR.md`.
- Add a deployed preview URL.
- Replace keyword retrieval with live Qdrant vector retrieval for a stronger future RAG layer.
