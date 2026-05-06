from typing import Any

from app.storage.notification_repository import get_default_notification_repository


def create_notification(
    tenant_id: str,
    case_id: str,
    recipient_role: str,
    message: str,
    event_type: str,
) -> dict[str, Any]:
    return get_default_notification_repository().create(
        tenant_id=tenant_id,
        case_id=case_id,
        recipient_role=recipient_role,
        message=message,
        event_type=event_type,
    )


def list_notifications(tenant_id: str) -> list[dict[str, Any]]:
    return get_default_notification_repository().list_for_tenant(tenant_id)
