from typing import Any

from app.storage.case_repository import get_default_case_repository


def save_case(case_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    return get_default_case_repository().save(case_id, payload)


def get_case(case_id: str) -> dict[str, Any] | None:
    return get_default_case_repository().get(case_id)


def list_cases() -> list[dict[str, Any]]:
    return get_default_case_repository().list()


def update_case(case_id: str, payload: dict[str, Any]) -> dict[str, Any] | None:
    return get_default_case_repository().update(case_id, payload)
