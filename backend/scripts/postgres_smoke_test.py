from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request


BASE_URL = os.getenv("SMOKE_BASE_URL", "http://localhost:8001")
TENANT_ID = "docker-smoke-company"


def request_json(method: str, path: str, payload: dict | None = None) -> dict:
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(f"{BASE_URL}{path}", data=data, headers=headers, method=method)
    with urllib.request.urlopen(request, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def wait_for_api() -> None:
    deadline = time.time() + 90
    last_error: Exception | None = None
    while time.time() < deadline:
        try:
            health = request_json("GET", "/health")
            if health.get("status") == "ok":
                return
        except (ConnectionResetError, TimeoutError, urllib.error.URLError) as exc:
            last_error = exc
        time.sleep(2)
    raise RuntimeError(f"API did not become healthy before timeout: {last_error}")


def main() -> None:
    wait_for_api()
    analysis = request_json("POST", "/cases/analyze", {
        "user_id": "docker-smoke-hr-001",
        "tenant_id": TENANT_ID,
        "role": "hr_specialist",
        "language": "ar",
        "case_text": "نحتاج إجراء إنهاء عقد لموظف بسبب مخالفة ونريد صياغة الرد.",
        "employee_id": "E-1001",
    })
    case_id = analysis["case_id"]
    saved_case = request_json("GET", f"/cases/{case_id}?tenant_id={TENANT_ID}")
    audit = request_json("GET", f"/cases/{case_id}/audit?tenant_id={TENANT_ID}")
    notifications = request_json("GET", f"/notifications?tenant_id={TENANT_ID}")

    assert saved_case["case_id"] == case_id
    assert saved_case["metadata"]["tenant_id"] == TENANT_ID
    assert audit["audit_event_count"] >= 1
    assert any(notification["case_id"] == case_id for notification in notifications["notifications"])

    print(json.dumps({
        "status": "ok",
        "case_id": case_id,
        "audit_event_count": audit["audit_event_count"],
        "notification_count": notifications["notification_count"],
    }, indent=2))


if __name__ == "__main__":
    main()
