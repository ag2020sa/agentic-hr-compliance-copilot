from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class UserRole(str, Enum):
    employee = "employee"
    hr_specialist = "hr_specialist"
    manager = "manager"
    compliance_officer = "compliance_officer"
    legal_reviewer = "legal_reviewer"


class Language(str, Enum):
    ar = "ar"
    en = "en"


class RiskLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class ApprovalDecision(str, Enum):
    approved = "approved"
    rejected = "rejected"
    needs_changes = "needs_changes"


class CaseRequest(BaseModel):
    user_id: str = Field(..., examples=["u-001"])
    tenant_id: str = Field(..., examples=["demo-company"])
    role: UserRole = Field(..., examples=["hr_specialist"])
    language: Language = Field(default=Language.ar)
    case_text: str = Field(..., min_length=5, examples=["الموظف يسأل عن رصيد الإجازة السنوية"])
    employee_id: Optional[str] = Field(default=None, examples=["E-1001"])
    metadata: Dict[str, Any] = Field(default_factory=dict)


class Citation(BaseModel):
    source_id: str
    title: str
    section: str
    snippet: str
    source_version: str
    effective_date: str
    confidence: float = Field(default=0.0, ge=0, le=1)


class ToolCall(BaseModel):
    tool_name: str
    input_summary: str
    output_summary: str
    status: str = "ok"


class WorkflowStep(BaseModel):
    step: str
    status: str
    details: Dict[str, Any] = Field(default_factory=dict)


class CaseResponse(BaseModel):
    case_id: str
    audit_event_id: str
    intent: str
    risk_level: RiskLevel
    answer_ar: str
    recommended_action: str
    requires_human_approval: bool
    citations: List[Citation] = Field(default_factory=list)
    tool_calls: List[ToolCall] = Field(default_factory=list)
    security_flags: List[str] = Field(default_factory=list)
    workflow_trace: List[WorkflowStep] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ApprovalRequest(BaseModel):
    approver_id: str
    approver_role: UserRole = Field(..., examples=["legal_reviewer"])
    decision: ApprovalDecision = Field(..., examples=["approved", "rejected", "needs_changes"])
    comment: Optional[str] = None


class FeedbackRequest(BaseModel):
    reviewer_id: str
    reviewer_role: UserRole = Field(..., examples=["hr_specialist"])
    rating: int = Field(..., ge=1, le=5, examples=[4])
    comment: Optional[str] = None


class EvaluationResult(BaseModel):
    test_name: str
    passed: bool
    score: float
    notes: str


class EvaluationReport(BaseModel):
    total_tests: int
    passed_tests: int
    average_score: float
    results: List[EvaluationResult]
