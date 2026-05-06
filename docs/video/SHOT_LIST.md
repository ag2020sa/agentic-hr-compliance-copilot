# Video Shot List

## 0:00 - 0:15 Intro

- Show `README.md` top section and architecture blueprint.
- Say the project is an Arabic-first agentic HR compliance copilot.

## 0:15 - 0:40 Architecture

- Show `architecture/agentic_hr_compliance_copilot_blueprint_v5.png`.
- Mention the eight-stage workflow: intake, classify, retrieve, tools, reason, approve, respond, audit.

## 0:40 - 1:10 API And Demo Report

- Show `docs/demo_artifacts/screenshots/demo_report.png`.
- Point to annual leave low-risk flow, termination high-risk approval, feedback, audit, analytics.

## 1:10 - 1:35 Swagger/API Surface

- Show `docs/demo_artifacts/screenshots/swagger_docs.png`.
- Mention endpoints: analyze, approve, feedback, audit, analytics, notifications, eval.

## 1:35 - 2:05 Governance

- Show `docs/PRESENTATION_GUIDE.md` or `docs/PROJECT_STATUS.md`.
- Mention RBAC, tenant isolation, citation enforcement, prompt-injection check, audit trail, prompt versioning, usage metrics.

## 2:05 - 2:30 Engineering Quality

- Show `.github/workflows/ci.yml` or terminal output from `make final-check`.
- Mention pytest, compileall, golden eval, Docker PostgreSQL smoke test.

## 2:30 - 2:45 Close

- Show `docs/demo_artifacts/README.md`.
- Close with: governed workflow system, not just a chatbot.
