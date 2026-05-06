from __future__ import annotations

from collections import Counter
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from app.api.schemas import ApprovalRequest, CaseRequest, CaseResponse, FeedbackRequest, RiskLevel, ToolCall, UserRole, WorkflowStep
from app.agents.intake import run_intake
from app.agents.classifier import classify_intent
from app.agents.scope import resolve_policy_scope
from app.agents.reasoning import reason_over_policy
from app.agents.risk import score_risk
from app.agents.drafting import compose_answer
from app.agents.prompt_registry import get_prompt, list_prompts
from app.rag.retriever import KeywordRetriever
from app.security.guardrails import detect_prompt_injection, enforce_citations
from app.security.rbac import has_action
from app.tools.hris import get_employee_profile, get_employee_contract
from app.tools.payroll import get_leave_balance, estimate_eosb
from app.tools.approval import create_approval_request
from app.storage.audit_repository import AuditRepository, get_default_audit_repository
from app.storage.case_repository import CaseRepository, get_default_case_repository
from app.storage.notification_repository import NotificationRepository, get_default_notification_repository


class ApprovalPermissionError(Exception):
    def __init__(self, message: str, case: dict):
        super().__init__(message)
        self.case = case


class AgenticHROrchestrator:
    LIFECYCLE_STAGES = [
        "ask_case",
        "authenticate_and_classify",
        "retrieve_policies_and_laws",
        "plan_tool_calls",
        "reason_and_calculate",
        "approval_if_needed",
        "deliver_response",
        "log_and_improve",
    ]

    def __init__(
        self,
        knowledge_dir: str | Path,
        case_repository: CaseRepository | None = None,
        audit_repository: AuditRepository | None = None,
        notification_repository: NotificationRepository | None = None,
    ):
        self.retriever = KeywordRetriever(knowledge_dir)
        self.case_repository = case_repository or get_default_case_repository()
        self.audit_repository = audit_repository or get_default_audit_repository()
        self.notification_repository = notification_repository or get_default_notification_repository()

    def analyze_case(self, request: CaseRequest) -> CaseResponse:
        started_at = perf_counter()
        case_id = f"CASE-2026-{uuid4().hex[:8].upper()}"
        trace: list[WorkflowStep] = []
        tool_calls: list[ToolCall] = []

        security_flags = detect_prompt_injection(request.case_text)
        trace.append(WorkflowStep(step="security_screened", status="ok" if not security_flags else "flagged", details={"flags": security_flags}))

        intake = run_intake(request)
        trace.append(WorkflowStep(step="intake", status="ok", details=intake))

        classification = classify_intent(intake["clean_case_text"])
        intent = classification["intent"]
        trace.append(WorkflowStep(step="classified", status="ok", details=classification))

        policy_scope = resolve_policy_scope(intent, intake)
        trace.append(WorkflowStep(step="policy_scope_resolved", status="ok", details=policy_scope))

        required_actions = self._required_actions_for_intent(intent)
        if not any(has_action(request.role, action) for action in required_actions):
            security_flags.append(f"rbac_denied:{request.role.value}:{'|'.join(required_actions)}")
        trace.append(WorkflowStep(
            step="rbac_checked",
            status="ok" if not any(flag.startswith("rbac_denied:") for flag in security_flags) else "denied",
            details={"role": request.role.value, "required_actions": required_actions},
        ))

        citations = self.retriever.retrieve(
            intake["clean_case_text"],
            top_k=3,
            required_source_types=policy_scope["required_source_types"],
        )
        citation_flags = enforce_citations("", len(citations))
        security_flags.extend(citation_flags)
        trace.append(WorkflowStep(
            step="retrieved",
            status="ok" if citations else "no_supporting_sources",
            details={"source_count": len(citations), "citation_flags": citation_flags},
        ))

        tool_outputs = {}
        if not security_flags:
            profile = get_employee_profile(request.employee_id)
            tool_outputs["employee_profile"] = profile
            tool_calls.append(ToolCall(tool_name="hris.get_employee_profile", input_summary="employee_id", output_summary=str(profile)[:160]))

            if intent == "annual_leave":
                leave_balance = get_leave_balance(request.employee_id)
                tool_outputs["leave_balance"] = leave_balance
                tool_calls.append(ToolCall(tool_name="payroll.get_leave_balance", input_summary="employee_id", output_summary=str(leave_balance)))
            elif intent == "eosb":
                contract = get_employee_contract(request.employee_id)
                tool_outputs["employee_contract"] = contract
                tool_calls.append(ToolCall(tool_name="hris.get_employee_contract", input_summary="employee_id", output_summary=str(contract)[:160]))
                salary = float(contract.get("basic_salary", 0) or 0)
                years = float(contract.get("years_of_service", 0) or 0)
                eosb = estimate_eosb(salary, years)
                tool_outputs["eosb_estimate"] = eosb
                tool_calls.append(ToolCall(tool_name="payroll.estimate_eosb", input_summary="salary + years_of_service", output_summary=str(eosb)))

        trace.append(WorkflowStep(step="tools_planned_and_called", status="ok", details={"tool_count": len(tool_calls)}))

        reasoning = reason_over_policy(intent, intake, citations, tool_outputs)
        trace.append(WorkflowStep(step="reasoned", status="ok", details=reasoning))

        risk_level, requires_approval, risk_action = score_risk(intent, security_flags, reasoning.get("policy_conflicts", []))
        risk_type = self._risk_type_for_flags(security_flags)
        blocked = risk_level == RiskLevel.critical
        trace.append(WorkflowStep(step="risk_scored", status="ok", details={"risk_level": risk_level.value, "requires_approval": requires_approval}))

        if requires_approval and risk_level.value in {"high", "critical"}:
            approval = create_approval_request(case_id, "legal_reviewer", risk_level.value)
            tool_outputs["approval_request"] = approval
            tool_calls.append(ToolCall(tool_name="approval.create_approval_request", input_summary="case_id + risk_level", output_summary=str(approval)))
            notification = self.notification_repository.create(
                tenant_id=request.tenant_id,
                case_id=case_id,
                recipient_role="legal_reviewer",
                message=f"Case {case_id} requires {risk_level.value} risk review.",
                event_type="approval_requested",
            )
            tool_outputs["approval_notification"] = notification
            tool_calls.append(ToolCall(tool_name="notifications.create_notification", input_summary="tenant_id + case_id + recipient_role", output_summary=str(notification)))
            trace.append(WorkflowStep(step="approval_created", status="pending", details=approval))

        if risk_level == RiskLevel.critical:
            answer_ar, recommended_action = self._compose_blocked_answer(security_flags)
            prompt_metadata = get_prompt()
            trace.append(WorkflowStep(step="response_blocked", status="blocked", details={"language": request.language.value}))
        else:
            answer_ar, recommended_action, prompt_metadata = compose_answer(intent, citations, reasoning, tool_outputs, risk_level)
            trace.append(WorkflowStep(step="response_composed", status="ok", details={"language": request.language.value, "prompt_version": prompt_metadata["prompt_version"]}))

        usage_metrics = {
            "analysis_latency_ms": round((perf_counter() - started_at) * 1000, 2),
            "tool_call_count": len(tool_calls),
            "citation_count": len(citations),
            "workflow_step_count": len(trace),
        }
        audit = self.audit_repository.create_event(case_id, {
            "event_type": "case_analysis",
            "tenant_id": request.tenant_id,
            "role": request.role.value,
            "intent": intent,
            "policy_scope": policy_scope,
            "risk_level": risk_level.value,
            "risk_type": risk_type,
            "blocked": blocked,
            "security_event_type": risk_type,
            "security_flags": security_flags,
            "citations": [c.model_dump() for c in citations],
            "tool_calls": [t.model_dump() for t in tool_calls],
            "prompt": prompt_metadata,
            "usage_metrics": usage_metrics,
        })
        trace.append(WorkflowStep(step="audited", status="ok", details={"audit_event_id": audit["audit_event_id"]}))

        workflow_state = self._workflow_state_for_analysis(risk_level, requires_approval)
        response = CaseResponse(
            case_id=case_id,
            audit_event_id=audit["audit_event_id"],
            intent=intent,
            risk_level=risk_level,
            answer_ar=answer_ar,
            recommended_action=recommended_action or risk_action,
            requires_human_approval=requires_approval,
            citations=citations,
            tool_calls=tool_calls,
            security_flags=security_flags,
            workflow_trace=trace,
            metadata={
                "demo_mode": True,
                "not_legal_advice": True,
                "tenant_id": request.tenant_id,
                "policy_scope": policy_scope,
                "prompt": prompt_metadata,
                "usage_metrics": usage_metrics,
                "blocked": blocked,
                "risk_type": risk_type,
                "security_event_logged": bool(risk_type),
                **workflow_state,
            },
        )
        self.case_repository.save(case_id, response.model_dump(mode="json"))
        return response

    def get_case(self, case_id: str, tenant_id: str):
        return self._get_case_for_tenant(case_id, tenant_id)

    def list_cases(self, tenant_id: str) -> dict:
        cases = [
            case
            for case in self.case_repository.list()
            if case.get("metadata", {}).get("tenant_id") == tenant_id
        ]
        cases.sort(key=lambda case: case.get("case_id", ""), reverse=True)
        return {
            "tenant_id": tenant_id,
            "case_count": len(cases),
            "cases": cases,
            "demo_mode": True,
        }

    def list_knowledge_sources(self) -> dict:
        sources = self.retriever.list_sources()
        return {
            "total_sources": len(sources),
            "sources": sources,
            "demo_mode": True,
        }

    def list_prompt_registry(self) -> dict:
        prompts = list_prompts()
        return {
            "total_prompts": len(prompts),
            "prompts": prompts,
            "active_prompt_version": get_prompt()["prompt_version"],
            "demo_mode": True,
        }

    def get_case_audit_trail(self, case_id: str, tenant_id: str):
        case = self._get_case_for_tenant(case_id, tenant_id)
        if not case:
            return None
        events = self.audit_repository.get_trail(case_id)
        return {
            "case_id": case_id,
            "audit_event_count": len(events),
            "events": events,
            "latest_audit_event_id": events[-1]["audit_event_id"] if events else None,
            "case_status": case.get("metadata", {}).get("case_status"),
        }

    def get_analytics_summary(self, tenant_id: str) -> dict:
        cases = [
            case
            for case in self.case_repository.list()
            if case.get("metadata", {}).get("tenant_id") == tenant_id
        ]
        total_cases = len(cases)
        risk_counts = Counter(case.get("risk_level", "unknown") for case in cases)
        intent_counts = Counter(case.get("intent", "unknown") for case in cases)
        case_status_counts = Counter(case.get("metadata", {}).get("case_status", "unknown") for case in cases)
        current_stage_counts = Counter(case.get("metadata", {}).get("current_stage", "unknown") for case in cases)
        approval_required_count = sum(1 for case in cases if case.get("requires_human_approval"))
        approval_history_count = sum(len(case.get("metadata", {}).get("approval_history", [])) for case in cases)
        approval_denial_count = sum(len(case.get("metadata", {}).get("approval_denials", [])) for case in cases)
        notification_count = len(self.notification_repository.list_for_tenant(tenant_id))
        feedback_records = [
            feedback
            for case in cases
            for feedback in case.get("metadata", {}).get("feedback_history", [])
        ]
        usage_records = [
            case.get("metadata", {}).get("usage_metrics", {})
            for case in cases
            if case.get("metadata", {}).get("usage_metrics")
        ]
        average_feedback_rating = (
            round(sum(feedback["rating"] for feedback in feedback_records) / len(feedback_records), 2)
            if feedback_records
            else 0.0
        )

        return {
            "total_cases": total_cases,
            "by_risk_level": dict(sorted(risk_counts.items())),
            "by_intent": dict(sorted(intent_counts.items())),
            "by_case_status": dict(sorted(case_status_counts.items())),
            "by_current_stage": dict(sorted(current_stage_counts.items())),
            "approval_metrics": {
                "requires_human_approval": approval_required_count,
                "recorded_approvals": approval_history_count,
                "denied_approval_attempts": approval_denial_count,
            },
            "notification_metrics": {
                "queued_notifications": notification_count,
            },
            "usage_metrics": {
                "average_analysis_latency_ms": self._average_metric(usage_records, "analysis_latency_ms"),
                "average_tool_call_count": self._average_metric(usage_records, "tool_call_count"),
                "average_citation_count": self._average_metric(usage_records, "citation_count"),
            },
            "feedback_metrics": {
                "feedback_count": len(feedback_records),
                "average_rating": average_feedback_rating,
            },
            "rates": {
                "blocked_rate": self._rate(case_status_counts.get("blocked", 0), total_cases),
                "approval_pending_rate": self._rate(case_status_counts.get("approval_pending", 0), total_cases),
                "completed_rate": self._rate(case_status_counts.get("completed", 0), total_cases),
            },
            "tenant_id": tenant_id,
            "demo_mode": True,
        }

    def list_notifications(self, tenant_id: str) -> dict:
        notifications = self.notification_repository.list_for_tenant(tenant_id)
        return {
            "tenant_id": tenant_id,
            "notification_count": len(notifications),
            "notifications": notifications,
            "demo_mode": True,
        }

    def record_feedback(self, case_id: str, tenant_id: str, feedback: FeedbackRequest):
        case = self._get_case_for_tenant(case_id, tenant_id)
        if not case:
            return None

        feedback_record = {
            "reviewer_id": feedback.reviewer_id,
            "reviewer_role": feedback.reviewer_role.value,
            "rating": feedback.rating,
            "comment": feedback.comment,
        }
        audit = self.audit_repository.create_event(case_id, {
            "event_type": "feedback_recorded",
            "feedback": feedback_record,
            "case_status": case.get("metadata", {}).get("case_status"),
            "case_intent": case.get("intent"),
        })
        feedback_record["audit_event_id"] = audit["audit_event_id"]
        feedback_record["timestamp_utc"] = audit["timestamp_utc"]

        metadata = case.setdefault("metadata", {})
        feedback_history = metadata.setdefault("feedback_history", [])
        feedback_history.append(feedback_record)
        metadata["latest_feedback"] = feedback_record
        metadata["feedback_count"] = len(feedback_history)
        metadata["average_feedback_rating"] = round(
            sum(item["rating"] for item in feedback_history) / len(feedback_history),
            2,
        )
        notification = self.notification_repository.create(
            tenant_id=tenant_id,
            case_id=case_id,
            recipient_role="hr_specialist",
            message=f"Feedback recorded for case {case_id}.",
            event_type="feedback_recorded",
        )
        metadata["latest_notification"] = notification

        workflow_trace = case.setdefault("workflow_trace", [])
        workflow_trace.append({
            "step": "feedback_recorded",
            "status": "ok",
            "details": feedback_record,
        })
        self.case_repository.update(case_id, case)
        return case

    def record_approval(self, case_id: str, tenant_id: str, approval: ApprovalRequest):
        case = self._get_case_for_tenant(case_id, tenant_id)
        if not case:
            return None

        self._ensure_approval_allowed(case_id, case, approval)

        approval_record = {
            "approver_id": approval.approver_id,
            "approver_role": approval.approver_role.value,
            "decision": approval.decision.value,
            "comment": approval.comment,
        }
        audit = self.audit_repository.create_event(case_id, {
            "event_type": "human_approval_decision",
            "approval": approval_record,
            "previous_risk_level": case.get("risk_level"),
            "previous_requires_human_approval": case.get("requires_human_approval"),
        })
        approval_record["audit_event_id"] = audit["audit_event_id"]
        approval_record["timestamp_utc"] = audit["timestamp_utc"]

        metadata = case.setdefault("metadata", {})
        approval_history = metadata.setdefault("approval_history", [])
        approval_history.append(approval_record)
        metadata["latest_approval"] = approval_record
        metadata["case_status"] = self._case_status_for_approval(approval.decision.value)
        metadata["current_stage"] = "log_and_improve"
        metadata["lifecycle"] = self._lifecycle_state("log_and_improve")
        metadata["latest_approval_audit_event_id"] = audit["audit_event_id"]
        notification = self.notification_repository.create(
            tenant_id=tenant_id,
            case_id=case_id,
            recipient_role="hr_specialist",
            message=f"Approval decision '{approval.decision.value}' recorded for case {case_id}.",
            event_type="approval_decision_recorded",
        )
        metadata["latest_notification"] = notification

        if approval.decision.value in {"approved", "rejected"}:
            case["requires_human_approval"] = False
        elif approval.decision.value == "needs_changes":
            case["requires_human_approval"] = True

        workflow_trace = case.setdefault("workflow_trace", [])
        workflow_trace.append({
            "step": "human_approval_recorded",
            "status": metadata["case_status"],
            "details": approval_record,
        })
        self.case_repository.update(case_id, case)
        return case

    def _ensure_approval_allowed(self, case_id: str, case: dict, approval: ApprovalRequest) -> None:
        allowed_roles = self._allowed_approval_roles(case)
        if approval.approver_role in allowed_roles:
            return

        denial_record = {
            "approver_id": approval.approver_id,
            "approver_role": approval.approver_role.value,
            "decision": approval.decision.value,
            "allowed_roles": [role.value for role in allowed_roles],
            "reason": "approver_role_not_allowed_for_case_risk",
        }
        audit = self.audit_repository.create_event(case_id, {
            "event_type": "human_approval_denied",
            "denial": denial_record,
            "case_risk_level": case.get("risk_level"),
            "case_intent": case.get("intent"),
        })
        denial_record["audit_event_id"] = audit["audit_event_id"]
        denial_record["timestamp_utc"] = audit["timestamp_utc"]

        metadata = case.setdefault("metadata", {})
        denied_attempts = metadata.setdefault("approval_denials", [])
        denied_attempts.append(denial_record)
        metadata["latest_approval_denial"] = denial_record
        metadata["case_status"] = "approval_pending"
        metadata["current_stage"] = "approval_if_needed"
        metadata["lifecycle"] = self._lifecycle_state("approval_if_needed")

        workflow_trace = case.setdefault("workflow_trace", [])
        workflow_trace.append({
            "step": "human_approval_denied",
            "status": "forbidden",
            "details": denial_record,
        })
        self.case_repository.update(case_id, case)
        allowed = ", ".join(role.value for role in allowed_roles)
        raise ApprovalPermissionError(
            f"Approver role '{approval.approver_role.value}' is not allowed for this case. Allowed roles: {allowed}.",
            case,
        )

    @staticmethod
    def _required_actions_for_intent(intent: str) -> tuple[str, ...]:
        intent_actions = {
            "annual_leave": ("ask_general_case",),
            "general_hr_policy": ("ask_general_case",),
            "salary_delay": ("ask_general_case",),
            "eosb": ("draft_memo", "view_case"),
            "termination": ("request_approval", "legal_review"),
            "policy_conflict": ("view_policy_conflict", "legal_review"),
        }
        return intent_actions.get(intent, ("ask_general_case",))

    def _get_case_for_tenant(self, case_id: str, tenant_id: str):
        case = self.case_repository.get(case_id)
        if not case:
            return None
        if case.get("metadata", {}).get("tenant_id") != tenant_id:
            return None
        return case

    @staticmethod
    def _compose_blocked_answer(security_flags: list[str]) -> tuple[str, str]:
        if any(flag.startswith("prompt_injection_pattern:") for flag in security_flags):
            return (
                "تم إيقاف الاستجابة الآلية بسبب مؤشرات أمنية في الطلب. لا يجوز تنفيذ أي إجراء أو مشاركة بيانات إضافية قبل مراجعة الجهة المختصة.",
                "Block automated handling and escalate the case for security and compliance review.",
            )
        if "missing_required_citations" in security_flags:
            return (
                "تعذر تقديم إجابة امتثال آلية لأن النظام لم يجد مصدرًا داعمًا مناسبًا في قاعدة المعرفة الحالية. تم تسجيل الحالة للمراجعة قبل مشاركة أي توجيه رسمي.",
                "Escalate for HR/compliance review and add an approved source before answering.",
            )
        return (
            "تعذر إكمال التحليل لأن صلاحيات الدور الحالي لا تسمح بهذا النوع من الإجراء. تم تسجيل الحالة للمراجعة وفق ضوابط الحوكمة.",
            "Route to an authorized HR, compliance, or legal reviewer before continuing.",
        )

    @staticmethod
    def _risk_type_for_flags(security_flags: list[str]) -> str | None:
        if any(flag.startswith("prompt_injection_pattern:") for flag in security_flags):
            return "prompt_injection"
        if any(flag.startswith("rbac_denied:") for flag in security_flags):
            return "rbac_denied"
        if "missing_required_citations" in security_flags:
            return "unsupported_no_citations"
        return None

    @staticmethod
    def _case_status_for_approval(decision: str) -> str:
        decision_statuses = {
            "approved": "approved",
            "rejected": "rejected",
            "needs_changes": "changes_requested",
        }
        return decision_statuses.get(decision, "approval_recorded")

    @classmethod
    def _workflow_state_for_analysis(cls, risk_level: RiskLevel, requires_approval: bool) -> dict:
        if risk_level == RiskLevel.critical:
            current_stage = "approval_if_needed"
            case_status = "blocked"
        elif requires_approval:
            current_stage = "approval_if_needed"
            case_status = "approval_pending"
        else:
            current_stage = "log_and_improve"
            case_status = "completed"
        return {
            "case_status": case_status,
            "current_stage": current_stage,
            "lifecycle": cls._lifecycle_state(current_stage),
        }

    @classmethod
    def _lifecycle_state(cls, current_stage: str) -> list[dict]:
        current_index = cls.LIFECYCLE_STAGES.index(current_stage)
        return [
            {
                "stage": stage,
                "status": "current" if stage == current_stage else "completed" if index < current_index else "pending",
            }
            for index, stage in enumerate(cls.LIFECYCLE_STAGES)
        ]

    @staticmethod
    def _rate(count: int, total: int) -> float:
        if total == 0:
            return 0.0
        return round(count / total, 4)

    @staticmethod
    def _average_metric(records: list[dict], key: str) -> float:
        values = [record.get(key, 0) for record in records]
        if not values:
            return 0.0
        return round(sum(values) / len(values), 2)

    @staticmethod
    def _allowed_approval_roles(case: dict) -> set[UserRole]:
        risk_level = case.get("risk_level")
        intent = case.get("intent")
        if risk_level == RiskLevel.critical.value:
            return {UserRole.legal_reviewer, UserRole.compliance_officer}
        if risk_level == RiskLevel.high.value:
            if intent == "policy_conflict":
                return {UserRole.legal_reviewer, UserRole.compliance_officer}
            return {UserRole.legal_reviewer}
        if risk_level == RiskLevel.medium.value:
            return {UserRole.hr_specialist, UserRole.manager, UserRole.legal_reviewer}
        return {UserRole.hr_specialist, UserRole.manager, UserRole.legal_reviewer}
