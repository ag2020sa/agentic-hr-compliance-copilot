from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from typing import Any, Protocol
from uuid import uuid4


class AuditRepository(Protocol):
    def create_event(self, case_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        ...

    def get_trail(self, case_id: str) -> list[dict[str, Any]]:
        ...


class InMemoryAuditRepository:
    """Replaceable audit store used by the demo API until durable audit logging is wired in."""

    def __init__(self) -> None:
        self._events_by_case: dict[str, list[dict[str, Any]]] = {}

    def create_event(self, case_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        event = {
            "audit_event_id": f"EVT-2026-{uuid4().hex[:10].upper()}",
            "case_id": case_id,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "payload": deepcopy(payload),
        }
        self._events_by_case.setdefault(case_id, []).append(event)
        return deepcopy(event)

    def get_trail(self, case_id: str) -> list[dict[str, Any]]:
        return [deepcopy(event) for event in self._events_by_case.get(case_id, [])]


_DEFAULT_AUDIT_REPOSITORY = InMemoryAuditRepository()


def get_default_audit_repository() -> AuditRepository:
    return _DEFAULT_AUDIT_REPOSITORY
