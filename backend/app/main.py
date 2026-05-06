from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.api.schemas import ApprovalRequest, CaseRequest, CaseResponse, EvaluationReport, FeedbackRequest
from app.core.settings import AppSettings
from app.core.orchestrator import AgenticHROrchestrator, ApprovalPermissionError
from app.eval.evaluation_suite import run_basic_evaluation
from app.storage.factory import build_storage_backends, initialize_storage_schema

BASE_DIR = Path(__file__).resolve().parents[1]
KNOWLEDGE_DIR = BASE_DIR / "data" / "knowledge"
settings = AppSettings.from_env()
storage = build_storage_backends(settings)
orchestrator = AgenticHROrchestrator(
    knowledge_dir=KNOWLEDGE_DIR,
    case_repository=storage.cases,
    audit_repository=storage.audit,
    notification_repository=storage.notifications,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_storage_schema(settings)
    yield


app = FastAPI(
    title="Agentic HR Compliance Copilot",
    description="Arabic-first secure multi-agent HR compliance copilot for portfolio use.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8001",
        "http://127.0.0.1:8001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok", "service": "agentic-hr-compliance-copilot", "demo_mode": True}


@app.post("/cases/analyze", response_model=CaseResponse)
def analyze_case(request: CaseRequest):
    return orchestrator.analyze_case(request)


@app.get("/cases")
def list_cases(tenant_id: str):
    return orchestrator.list_cases(tenant_id)


@app.get("/cases/{case_id}")
def get_case(case_id: str, tenant_id: str):
    case = orchestrator.get_case(case_id, tenant_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found in in-memory demo store")
    return case


@app.get("/cases/{case_id}/audit")
def get_case_audit(case_id: str, tenant_id: str):
    audit_trail = orchestrator.get_case_audit_trail(case_id, tenant_id)
    if not audit_trail:
        raise HTTPException(status_code=404, detail="Case not found in in-memory demo store")
    return audit_trail


@app.post("/cases/{case_id}/approve")
def approve_case(case_id: str, tenant_id: str, approval: ApprovalRequest):
    try:
        case = orchestrator.record_approval(case_id, tenant_id, approval)
    except ApprovalPermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    if not case:
        raise HTTPException(status_code=404, detail="Case not found in in-memory demo store")
    return case


@app.get("/analytics/summary")
def analytics_summary(tenant_id: str):
    return orchestrator.get_analytics_summary(tenant_id)


@app.get("/documents/sources")
def list_document_sources():
    return orchestrator.list_knowledge_sources()


@app.get("/llmops/prompts")
def list_prompt_registry():
    return orchestrator.list_prompt_registry()


@app.get("/notifications")
def list_notifications(tenant_id: str):
    return orchestrator.list_notifications(tenant_id)


@app.post("/cases/{case_id}/feedback")
def record_feedback(case_id: str, tenant_id: str, feedback: FeedbackRequest):
    case = orchestrator.record_feedback(case_id, tenant_id, feedback)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found in in-memory demo store")
    return case


@app.post("/eval/run", response_model=EvaluationReport)
def run_eval():
    return run_basic_evaluation(KNOWLEDGE_DIR)
