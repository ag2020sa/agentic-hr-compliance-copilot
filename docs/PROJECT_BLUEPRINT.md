# Project Blueprint - Agentic HR Compliance Copilot

## 1. Product Vision

Build a secure, Arabic-first, source-grounded AI copilot that helps employees, HR specialists, managers, compliance officers, and legal reviewers handle HR compliance cases with clear citations, workflow automation, approval routing, and audit-ready traceability.

The project is designed as a strong portfolio system for **Applied Generative AI / RAG / AI Agents / Secure AI / LLMOps** roles in regulated Saudi enterprise environments.

## 2. Non-Negotiable Design Principles

1. **No source, no answer:** every compliance answer should be grounded in retrieved source material.
2. **Human approval for risk:** legal, financial, termination, disciplinary, or policy-conflict cases must route to HR/legal approval.
3. **Audit by default:** every case, tool call, source, risk decision, and final answer gets an audit event ID.
4. **Arabic-first UX:** the system should produce high-quality Arabic answers, with English technical metadata if needed.
5. **Security-aware AI:** prompt injection, PII leakage, tenant mixing, and unsafe tool use must be controlled.
6. **Portfolio realism:** simulated HR systems are acceptable for MVP, but interfaces should look enterprise-ready.

## 3. Personas

| Persona | Needs | Permissions |
|---|---|---|
| Employee | Ask about leave, salary, HR procedures, contract terms | Self-service answers only |
| HR Specialist | Review cases, generate memos, check policy rules | Case access and draft approval |
| Manager | Approve leave or HR workflows | Team-level approval |
| Compliance Officer | Detect policy conflicts and risk | Policy and audit access |
| Legal Reviewer | Review high-risk cases | Legal escalation workflow |

## 4. MVP Scope

### Included

- FastAPI backend.
- Case analysis endpoint.
- Simple custom agent orchestrator.
- Intake, retrieval, reasoning, calculation, drafting, risk, and audit agents.
- Simulated HRIS/payroll/approval tools.
- Sample knowledge base documents.
- Basic retrieval using local keyword scoring in starter mode.
- Architecture prepared for Qdrant; current MVP uses local keyword retrieval.
- PII redaction.
- Prompt injection detection.
- Human approval flag.
- Audit event ID.
- Evaluation fixture examples.

### Not included in MVP

- Production legal database.
- Real government/HRIS integrations.
- Real employee private data.
- Final legal interpretation.
- Multi-tenant production auth.
- Kubernetes deployment as a mandatory first milestone.

## 5. Primary Use Cases

### UC-01: Annual Leave Eligibility

User asks whether they are eligible for annual leave. The system retrieves HR policy and law snippets, checks simulated leave balance, and returns a grounded answer.

### UC-02: End-of-Service Benefit Estimate

HR user enters employment duration, salary, and contract type. The system performs a controlled preliminary calculation, shows assumptions, and flags HR approval.

### UC-03: Policy Conflict Detection

HR asks whether an internal policy conflicts with a higher-level rule. The system compares sources and flags compliance risk.

### UC-04: Salary Delay Complaint

Employee asks what to do if salary is delayed. The system provides steps, required evidence, and escalation path.

### UC-05: Termination / Probation / Disciplinary Action

System classifies the case as high risk and prepares an approval package for HR/legal review.

## 6. System Layers

| Layer | Description |
|---|---|
| Users & Channels | Web portal, dashboard, Arabic chat interface, API, notifications |
| Agentic Workflow Orchestrator | Central planner and state manager |
| Specialized Agents | Intake, retrieval, reasoning, calculator, drafting, risk, audit |
| Knowledge & Data Layer | Saudi labor-law sources, company policies, contracts, SOPs, historical cases |
| Enterprise Tools | Simulated HRIS, payroll, case management, document management, approvals |
| Security & Governance | RBAC, tenant isolation, PII controls, citations, audit retention |
| LLMOps & Observability | Tracing, prompt registry, evaluation, latency/cost monitoring, CI/CD |
| Outputs | Grounded answer, recommendation, memo, approval package, risk flag, audit trail |

## 7. Risk Ladder

| Risk Level | Conditions | System Action |
|---|---|---|
| Low | General HR procedure, no private data, no financial impact | Auto-answer with citations |
| Medium | Case-specific employee data or policy ambiguity | HR review recommended |
| High | Termination, disciplinary action, salary dispute, policy conflict | HR/legal approval required |
| Critical | Data leakage, unsafe instruction, cross-tenant access, legal escalation | Block, log, and escalate |

## 8. Success Criteria

- User receives a grounded answer with at least one citation.
- System records an audit event ID for every response.
- Risky cases are not auto-approved.
- PII is redacted in logs and generated outputs.
- Evaluation suite detects missing citations, unsafe answers, and bad tool routing.
- The repository can be shown confidently in a technical interview.
