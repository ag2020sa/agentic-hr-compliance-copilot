from __future__ import annotations

from copy import deepcopy
from typing import Any, Protocol


class CaseRepository(Protocol):
    def save(self, case_id: str, payload: dict[str, Any]) -> dict[str, str]:
        ...

    def get(self, case_id: str) -> dict[str, Any] | None:
        ...

    def list(self) -> list[dict[str, Any]]:
        ...

    def update(self, case_id: str, payload: dict[str, Any]) -> dict[str, Any] | None:
        ...


class InMemoryCaseRepository:
    """Replaceable case store used by the demo API until PostgreSQL is wired in."""

    def __init__(self) -> None:
        self._cases: dict[str, dict[str, Any]] = {}

    def save(self, case_id: str, payload: dict[str, Any]) -> dict[str, str]:
        self._cases[case_id] = deepcopy(payload)
        return {"case_id": case_id, "status": "saved"}

    def get(self, case_id: str) -> dict[str, Any] | None:
        case = self._cases.get(case_id)
        return deepcopy(case) if case else None

    def list(self) -> list[dict[str, Any]]:
        return [deepcopy(case) for case in self._cases.values()]

    def update(self, case_id: str, payload: dict[str, Any]) -> dict[str, Any] | None:
        if case_id not in self._cases:
            return None
        self._cases[case_id] = deepcopy(payload)
        return deepcopy(self._cases[case_id])


_DEFAULT_CASE_REPOSITORY = InMemoryCaseRepository()


def get_default_case_repository() -> CaseRepository:
    return _DEFAULT_CASE_REPOSITORY
