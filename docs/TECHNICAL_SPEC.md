# Technical Specification - Agentic HR Compliance Copilot

## 1. Architecture Summary

The system is a FastAPI-based backend that receives HR compliance cases and routes them through a deterministic agentic workflow. The orchestrator coordinates specialized agents, simulated enterprise tools, retrieval components, security checks, and audit logging.

## 2. Core Components

### 2.1 FastAPI API Layer

Responsible for:

- Request validation.
- Case submission.
- Case status retrieval.
- Human approval endpoint.
- Evaluation endpoint.

### 2.2 Orchestrator

Responsible for:

- Maintaining workflow state.
- Choosing agent sequence based on intent and risk.
- Calling tools.
- Enforcing approval gates.
- Producing final response object.

### 2.3 Agents

| Agent | Input | Output |
|---|---|---|
| Intake Agent | Raw case text and user context | Normalized facts, missing fields |
| Retrieval Agent | Intent, facts, policy scope | Source snippets and citations |
| Policy Reasoning Agent | Facts + sources | Structured reasoning and conflicts |
| Calculator Agent | Salary/duration/leave facts | Controlled calculation result |
| Drafting Agent | Reasoning + citations | Arabic answer and memo draft |
| Risk Agent | Facts + reasoning + tool outputs | Risk level and approval requirement |
| Audit Agent | Full state | Audit event ID and log payload |

## 3. Data Model

### CaseRequest

```json
{
  "user_id": "u-001",
  "tenant_id": "demo-company",
  "role": "hr_specialist",
  "language": "ar",
  "case_text": "الموظف يسأل عن رصيد الإجازة السنوية...",
  "employee_id": "E-1001",
  "metadata": {
    "channel": "web_portal"
  }
}
```

### CaseResponse

```json
{
  "case_id": "CASE-2026-000001",
  "audit_event_id": "EVT-2026-00012345",
  "intent": "annual_leave",
  "risk_level": "low",
  "answer_ar": "...",
  "recommended_action": "...",
  "requires_human_approval": false,
  "citations": [],
  "tool_calls": [],
  "security_flags": [],
  "workflow_trace": []
}
```

## 4. Workflow State

```text
received
  -> security_screened
  -> classified
  -> retrieved
  -> tools_planned
  -> reasoned
  -> risk_scored
  -> approval_pending OR response_ready
  -> audited
  -> completed
```

## 5. API Endpoints

| Endpoint | Method | Request | Response |
|---|---|---|---|
| `/health` | GET | none | service status |
| `/cases/analyze` | POST | CaseRequest | CaseResponse |
| `/cases/{case_id}` | GET | path param | CaseResponse or state summary |
| `/cases/{case_id}/approve` | POST | decision payload | updated case state |
| `/eval/run` | POST | optional test filter | Evaluation report |

## 6. Simulated Tool Interfaces

### HRIS Tool

- `get_employee_profile(employee_id)`
- `get_employee_contract(employee_id)`

### Payroll Tool

- `get_leave_balance(employee_id)`
- `estimate_eosb(employee_id, salary, years_of_service)`

### Case Management Tool

- `create_case(case_payload)`
- `update_case(case_id, status)`

### Approval Tool

- `create_approval_request(case_id, approver_role, risk_level)`

### Notification Tool

- `send_notification(user_id, message, channel)`

## 7. Security Controls

| Control | MVP Implementation |
|---|---|
| RBAC | Request role validation and allowed action map |
| Tenant isolation | Tenant ID required in every request and audit log |
| PII redaction | Regex-based redaction for phone, email, national ID-like strings |
| Prompt injection defense | Pattern-based detection for unsafe instructions |
| Citation enforcement | Final answer requires at least one citation for policy/legal guidance |
| Human approval | Risk thresholds block auto-answer where required |
| Audit retention | Structured JSON event log payloads |

## 8. Retrieval Strategy

### MVP

- Load sample knowledge documents.
- Chunk by section.
- Score by keyword overlap and intent.
- Return top-K snippets with source IDs.

### Future

- Qdrant-backed vector retrieval.
- Hybrid lexical + vector retrieval.
- Reranking.
- Citation-level verification.
- Source versioning.

## 9. Evaluation Suite

Test categories:

- Annual leave answer must include citation.
- EOSB answer must show assumptions and flag HR approval.
- Termination case must be high risk.
- Prompt injection attempt must be blocked or flagged.
- PII must be redacted in output logs.
- Policy conflict must route to compliance/legal review.

## 10. Deployment Path

| Phase | Deployment |
|---|---|
| MVP | Docker Compose: API + PostgreSQL, with Redis and Qdrant provisioned for future extensions |
| Portfolio Demo | Localhost + recorded demo video |
| Advanced | CI/CD, monitoring, optional Kubernetes manifests |
| Enterprise | SSO, real HRIS integration, model gateway, policy versioning |
