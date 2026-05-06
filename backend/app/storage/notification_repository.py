from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from typing import Any, Protocol
from uuid import uuid4


class NotificationRepository(Protocol):
    def create(
        self,
        tenant_id: str,
        case_id: str,
        recipient_role: str,
        message: str,
        event_type: str,
    ) -> dict[str, Any]:
        ...

    def list_for_tenant(self, tenant_id: str) -> list[dict[str, Any]]:
        ...


class InMemoryNotificationRepository:
    """Replaceable notification outbox used by the demo API until a queue is wired in."""

    def __init__(self) -> None:
        self._notifications: list[dict[str, Any]] = []

    def create(
        self,
        tenant_id: str,
        case_id: str,
        recipient_role: str,
        message: str,
        event_type: str,
    ) -> dict[str, Any]:
        notification = {
            "notification_id": f"NTF-{uuid4().hex[:10].upper()}",
            "tenant_id": tenant_id,
            "case_id": case_id,
            "recipient_role": recipient_role,
            "message": message,
            "event_type": event_type,
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "status": "queued_demo",
        }
        self._notifications.append(notification)
        return deepcopy(notification)

    def list_for_tenant(self, tenant_id: str) -> list[dict[str, Any]]:
        return [
            deepcopy(notification)
            for notification in self._notifications
            if notification["tenant_id"] == tenant_id
        ]


_DEFAULT_NOTIFICATION_REPOSITORY = InMemoryNotificationRepository()


def get_default_notification_repository() -> NotificationRepository:
    return _DEFAULT_NOTIFICATION_REPOSITORY
