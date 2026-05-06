from typing import Any

from app.storage.audit_repository import get_default_audit_repository


def create_audit_event(case_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    return get_default_audit_repository().create_event(case_id, payload)


def get_audit_trail(case_id: str) -> list[dict[str, Any]]:
    return get_default_audit_repository().get_trail(case_id)
