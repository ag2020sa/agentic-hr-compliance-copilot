from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request


BASE_URL = os.getenv("DEMO_BASE_URL", "http://localhost:8001")
TENANT_ID = os.getenv("DEMO_TENANT_ID", f"demo-run-{int(time.time())}")


def request_json(method: str, path: str, payload: dict | None = None) -> dict:
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(f"{BASE_URL}{path}", data=data, headers=headers, method=method)
    with urllib.request.urlopen(request, timeout=15) as response:
        return json.loads(response.read().decode("utf-8"))


def wait_for_api() -> None:
    deadline = time.time() + 90
    last_error: Exception | None = None
    while time.time() < deadline:
        try:
            if request_json("GET", "/health").get("status") == "ok":
                return
        except (ConnectionResetError, TimeoutError, urllib.error.URLError) as exc:
            last_error = exc
        time.sleep(2)
    raise RuntimeError(f"API did not become healthy before timeout: {last_error}")


def query(params: dict[str, str]) -> str:
    return urllib.parse.urlencode(params)


def analyze_case(payload: dict) -> dict:
    return request_json("POST", "/cases/analyze", payload)


def run_demo() -> dict:
    wait_for_api()

    annual_leave = analyze_case({
        "user_id": "demo-employee-001",
        "tenant_id": TENANT_ID,
        "role": "employee",
        "language": "ar",
        "case_text": "أرغب في معرفة رصيد الإجازة السنوية والإجراء المطلوب للتقديم.",
        "employee_id": "E-1001",
    })

    termination = analyze_case({
        "user_id": "demo-hr-001",
        "tenant_id": TENANT_ID,
        "role": "hr_specialist",
        "language": "ar",
        "case_text": "نحتاج إجراء إنهاء عقد لموظف بسبب مخالفة ونريد صياغة الرد.",
        "employee_id": "E-1001",
    })
    termination_case_id = termination["case_id"]
    tenant_query = query({"tenant_id": TENANT_ID})

    approved_case = request_json("POST", f"/cases/{termination_case_id}/approve?{tenant_query}", {
        "approver_id": "demo-legal-001",
        "approver_role": "legal_reviewer",
        "decision": "approved",
        "comment": "Demo legal approval recorded.",
    })

    feedback_case = request_json("POST", f"/cases/{termination_case_id}/feedback?{tenant_query}", {
        "reviewer_id": "demo-hr-review-001",
        "reviewer_role": "hr_specialist",
        "rating": 5,
        "comment": "Demo workflow is complete and auditable.",
    })

    audit = request_json("GET", f"/cases/{termination_case_id}/audit?{tenant_query}")
    analytics = request_json("GET", f"/analytics/summary?{tenant_query}")
    notifications = request_json("GET", f"/notifications?{tenant_query}")
    documents = request_json("GET", "/documents/sources")
    prompts = request_json("GET", "/llmops/prompts")
    evaluation = request_json("POST", "/eval/run")

    return {
        "status": "ok",
        "base_url": BASE_URL,
        "tenant_id": TENANT_ID,
        "scenarios": {
            "annual_leave": {
                "case_id": annual_leave["case_id"],
                "intent": annual_leave["intent"],
                "risk_level": annual_leave["risk_level"],
                "case_status": annual_leave["metadata"]["case_status"],
                "citation_count": len(annual_leave["citations"]),
                "tool_calls": [tool["tool_name"] for tool in annual_leave["tool_calls"]],
            },
            "termination_approval": {
                "case_id": termination_case_id,
                "intent": termination["intent"],
                "initial_risk_level": termination["risk_level"],
                "initial_case_status": termination["metadata"]["case_status"],
                "approved_case_status": approved_case["metadata"]["case_status"],
                "requires_human_approval_after_decision": approved_case["requires_human_approval"],
            },
            "feedback": {
                "feedback_count": feedback_case["metadata"]["feedback_count"],
                "average_feedback_rating": feedback_case["metadata"]["average_feedback_rating"],
            },
            "audit": {
                "audit_event_count": audit["audit_event_count"],
                "event_types": [event["payload"].get("event_type", "case_analysis") for event in audit["events"]],
            },
            "analytics": {
                "total_cases": analytics["total_cases"],
                "by_case_status": analytics["by_case_status"],
                "approval_metrics": analytics["approval_metrics"],
                "feedback_metrics": analytics["feedback_metrics"],
                "notification_metrics": analytics["notification_metrics"],
                "usage_metrics": analytics["usage_metrics"],
            },
            "llmops_and_documents": {
                "document_sources": documents["total_sources"],
                "active_prompt_version": prompts["active_prompt_version"],
                "evaluation": {
                    "passed_tests": evaluation["passed_tests"],
                    "total_tests": evaluation["total_tests"],
                    "average_score": evaluation["average_score"],
                },
            },
            "notifications": {
                "notification_count": notifications["notification_count"],
                "event_types": sorted({notification["event_type"] for notification in notifications["notifications"]}),
            },
        },
    }


def main() -> None:
    print(json.dumps(run_demo(), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
