from typing import Dict, Any
from uuid import uuid4


def create_approval_request(case_id: str, approver_role: str, risk_level: str) -> Dict[str, Any]:
    return {
        "approval_id": f"APR-{uuid4().hex[:10].upper()}",
        "case_id": case_id,
        "approver_role": approver_role,
        "risk_level": risk_level,
        "status": "pending",
    }
