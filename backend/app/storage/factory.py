from __future__ import annotations

from dataclasses import dataclass

from app.core.settings import AppSettings
from app.storage.audit_repository import AuditRepository, get_default_audit_repository
from app.storage.case_repository import CaseRepository, get_default_case_repository
from app.storage.notification_repository import NotificationRepository, get_default_notification_repository


@dataclass(frozen=True)
class StorageBackends:
    cases: CaseRepository
    audit: AuditRepository
    notifications: NotificationRepository


def build_storage_backends(settings: AppSettings | None = None) -> StorageBackends:
    settings = settings or AppSettings.from_env()
    if settings.uses_postgres:
        if not settings.database_url:
            raise ValueError("DATABASE_URL is required when APP_STORAGE_BACKEND=postgres.")
        from app.storage.postgres_repository import (
            PostgresAuditRepository,
            PostgresCaseRepository,
            PostgresNotificationRepository,
        )

        return StorageBackends(
            cases=PostgresCaseRepository(settings.database_url),
            audit=PostgresAuditRepository(settings.database_url),
            notifications=PostgresNotificationRepository(settings.database_url),
        )

    return StorageBackends(
        cases=get_default_case_repository(),
        audit=get_default_audit_repository(),
        notifications=get_default_notification_repository(),
    )


def initialize_storage_schema(settings: AppSettings | None = None) -> None:
    settings = settings or AppSettings.from_env()
    if settings.uses_postgres:
        if not settings.database_url:
            raise ValueError("DATABASE_URL is required when APP_STORAGE_BACKEND=postgres.")
        from app.storage.postgres_repository import initialize_postgres_schema

        initialize_postgres_schema(settings.database_url)
