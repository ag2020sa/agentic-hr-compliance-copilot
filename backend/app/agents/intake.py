from typing import Dict, Any
from app.api.schemas import CaseRequest
from app.security.pii import redact_pii


def run_intake(request: CaseRequest) -> Dict[str, Any]:
    clean_text = redact_pii(request.case_text)
    missing = []
    if not request.employee_id and any(k in request.case_text.lower() for k in ["leave", "eosb", "salary", "راتب", "إجاز"]):
        missing.append("employee_id")
    return {
        "clean_case_text": clean_text,
        "missing_fields": missing,
        "tenant_id": request.tenant_id,
        "role": request.role.value,
        "language": request.language.value,
    }
