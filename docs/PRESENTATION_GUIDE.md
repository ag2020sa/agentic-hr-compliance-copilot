# Presentation Guide

## Two-Minute Talk Track

This project is an Arabic-first Agentic HR Compliance Copilot for Saudi HR and labor-law workflows. It is designed to show how enterprise AI can go beyond a simple RAG chatbot and become an auditable workflow system.

The core workflow follows the architecture blueprint: intake, classification, source retrieval, tool planning, reasoning, approval routing, grounded response delivery, and audit/improvement. A low-risk annual leave case returns a cited Arabic answer and calls simulated HRIS/payroll tools. A high-risk termination case triggers legal approval, records the decision, sends notifications, and updates analytics.

The governance layer is the important part: RBAC, tenant isolation, prompt-injection detection, citation enforcement, policy/law source scoping, audit trails, source versions, prompt version metadata, and latency/tool usage metrics. The storage layer supports both in-memory demo mode and PostgreSQL-backed persistence through repository adapters.

For engineering quality, the project includes pytest coverage, golden evaluation fixtures, Docker Compose with PostgreSQL plus optional Redis/Qdrant services for the target architecture path, a demo runner, a PostgreSQL smoke test, and GitHub Actions CI.

## Live Demo Flow

```bash
make portfolio-check
make frontend
```

Show these outputs:

- Dashboard Workspace: annual leave and termination cases, citations, tool calls, and approval state.
- Dashboard Audit: case analysis, human approval decision, and feedback events.
- Dashboard Ops: analytics, document sources, prompt registry, and evaluation output.
- API artifacts: `docs/demo_artifacts/demo_report.html`, `demo_output.json`, and Swagger screenshot.
- Screenshots: `frontend_workspace_demo.png`, `frontend_audit_demo.png`, `frontend_ops_demo.png`, `demo_report.png`, and `swagger_docs.png`.

## What To Emphasize

- This is a governed workflow system, not a chat UI.
- Every answer is source-grounded and audit-linked.
- High-risk actions require human approval.
- Tenant isolation prevents cross-company leakage.
- CI and Docker smoke tests make the demo repeatable.
- Saved backend and frontend artifacts make the demo reviewable even without rerunning the API.

## Current Remaining Polish

- Record the 2-3 minute demo video using `docs/video/VIDEO_SCRIPT_AR.md` and `docs/video/SLIDES.html`.
- Optionally add a deployed preview URL.
