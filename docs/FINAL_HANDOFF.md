# Final Handoff

This project is complete as a portfolio-ready engineering artifact.

## Fast Verification

```bash
make final-check
```

This runs tests, compile checks, and the golden evaluation suite.
It also starts the Docker PostgreSQL stack, runs the smoke test, installs frontend dependencies, and runs the Playwright dashboard E2E test.

## Full Portfolio Verification

```bash
make portfolio-check
```

This starts Docker Compose, runs the PostgreSQL smoke test, exports demo artifacts, and captures screenshots.

## Run The API Demo

```bash
make docker-smoke
make demo
```

The API runs at:

```text
http://localhost:8001
```

## Run The Dashboard

In a second terminal:

```bash
make frontend
```

Open:

```text
http://localhost:5173
```

The dashboard connects to the Docker API, lists tenant-scoped cases, submits new HR cases, records approvals and feedback, loads audit trails, shows analytics, notifications, knowledge sources, prompts, and evaluation output.

Run the dashboard E2E test directly:

```bash
make frontend-e2e
```

Generate dashboard screenshots for the portfolio/demo deck:

```bash
make frontend-demo-artifacts
```

Stop the stack with:

```bash
make docker-down
```

## Record The Video

```bash
make open-recording-kit
```

Use:

- `docs/video/VIDEO_SCRIPT_AR.md`
- `docs/video/SHOT_LIST.md`
- `docs/video/SLIDES.html`
- `docs/video/RECORDING_CHECKLIST.md`

## Review Assets

- `docs/PROJECT_STATUS.md`
- `docs/DEPLOYMENT.md`
- `docs/PORTFOLIO_SUBMISSION.md`
- `docs/PRESENTATION_GUIDE.md`
- `docs/demo_artifacts/README.md`
- `docs/demo_artifacts/demo_report.html`
- `docs/demo_artifacts/screenshots/demo_report.png`
- `docs/demo_artifacts/screenshots/swagger_docs.png`
- `docs/demo_artifacts/screenshots/frontend_dashboard.png`
- `docs/demo_artifacts/screenshots/frontend_workspace_demo.png`
- `docs/demo_artifacts/screenshots/frontend_audit_demo.png`
- `docs/demo_artifacts/screenshots/frontend_ops_demo.png`
- `docs/demo_artifacts/frontend_demo_artifacts.json`
- `frontend_mock/index.html`
- `frontend_mock/tests/dashboard.spec.js`

## Final State

- Portfolio readiness: 100% as a complete API + dashboard product.
- Code verification: `make final-check` passing with Playwright E2E.
- Demo assets: generated through `make portfolio-check`.
- Recording kit: prepared.
- Remaining work: optional video recording, deployed preview URL, and future vector-search enhancement outside the completed portfolio scope.
