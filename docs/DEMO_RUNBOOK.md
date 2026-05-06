# Demo Runbook

This runbook shows the portfolio-ready demo path for the Agentic HR Compliance Copilot.

## Start The Stack

```bash
make docker-smoke
```

The API is exposed at:

```bash
http://localhost:8001
```

## Run The Full Demo

```bash
make demo
```

## Export Demo Artifacts

```bash
make demo-artifacts
```

This writes reusable output files into `docs/demo_artifacts`.

## Export Demo Screenshots

```bash
make demo-screenshots
```

This writes presentation screenshots into `docs/demo_artifacts/screenshots`.

The demo runner creates a fresh tenant and executes:

- Annual leave grounded answer with citations and tool calls.
- High-risk termination case.
- Legal approval decision.
- HR feedback recording.
- Audit trail retrieval.
- Analytics summary.
- Notifications outbox check.
- Document source registry check.
- Active prompt registry check.
- Golden evaluation suite.

## Expected Signals

- Annual leave case returns `risk_level = low` and `case_status = completed`.
- Termination case starts as `risk_level = high` and `case_status = approval_pending`.
- Legal approval changes the case to `case_status = approved`.
- Feedback count becomes `1`.
- Audit trail includes `case_analysis`, `human_approval_decision`, and `feedback_recorded`.
- Evaluation reports `5/5` passed with average score `1.0`.

## Stop The Stack

```bash
make docker-down
```
