from __future__ import annotations

from pathlib import Path
from typing import Any

try:
    import psycopg
    from psycopg.rows import dict_row
    from psycopg.types.json import Jsonb
except ModuleNotFoundError:
    psycopg = None
    dict_row = None
    Jsonb = None


SCHEMA_PATH = Path(__file__).resolve().parents[2] / "db" / "schema.sql"


def _require_psycopg() -> None:
    if psycopg is None or Jsonb is None or dict_row is None:
        raise RuntimeError("psycopg is required for APP_STORAGE_BACKEND=postgres. Install backend/requirements.txt.")


def initialize_postgres_schema(database_url: str) -> None:
    _require_psycopg()
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    with psycopg.connect(database_url) as connection:
        with connection.cursor() as cursor:
            cursor.execute(schema_sql)
        connection.commit()


class PostgresCaseRepository:
    def __init__(self, database_url: str) -> None:
        self.database_url = database_url

    def save(self, case_id: str, payload: dict[str, Any]) -> dict[str, str]:
        _require_psycopg()
        tenant_id = payload.get("metadata", {}).get("tenant_id")
        case_status = payload.get("metadata", {}).get("case_status")
        current_stage = payload.get("metadata", {}).get("current_stage")
        with psycopg.connect(self.database_url) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO cases (
                        case_id, tenant_id, intent, risk_level, case_status,
                        current_stage, requires_human_approval, payload
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (case_id) DO UPDATE SET
                        tenant_id = EXCLUDED.tenant_id,
                        intent = EXCLUDED.intent,
                        risk_level = EXCLUDED.risk_level,
                        case_status = EXCLUDED.case_status,
                        current_stage = EXCLUDED.current_stage,
                        requires_human_approval = EXCLUDED.requires_human_approval,
                        payload = EXCLUDED.payload,
                        updated_at = now()
                    """,
                    (
                        case_id,
                        tenant_id,
                        payload.get("intent"),
                        payload.get("risk_level"),
                        case_status,
                        current_stage,
                        payload.get("requires_human_approval"),
                        Jsonb(payload),
                    ),
                )
            connection.commit()
        return {"case_id": case_id, "status": "saved"}

    def get(self, case_id: str) -> dict[str, Any] | None:
        _require_psycopg()
        with psycopg.connect(self.database_url, row_factory=dict_row) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT payload FROM cases WHERE case_id = %s", (case_id,))
                row = cursor.fetchone()
        return row["payload"] if row else None

    def list(self) -> list[dict[str, Any]]:
        _require_psycopg()
        with psycopg.connect(self.database_url, row_factory=dict_row) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT payload FROM cases ORDER BY created_at ASC")
                rows = cursor.fetchall()
        return [row["payload"] for row in rows]

    def update(self, case_id: str, payload: dict[str, Any]) -> dict[str, Any] | None:
        if self.get(case_id) is None:
            return None
        self.save(case_id, payload)
        return self.get(case_id)


class PostgresAuditRepository:
    def __init__(self, database_url: str) -> None:
        self.database_url = database_url

    def create_event(self, case_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        _require_psycopg()
        event_type = payload.get("event_type")
        with psycopg.connect(self.database_url, row_factory=dict_row) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO audit_events (case_id, event_type, payload)
                    VALUES (%s, %s, %s)
                    RETURNING audit_event_id, case_id, timestamp_utc, payload
                    """,
                    (case_id, event_type, Jsonb(payload)),
                )
                row = cursor.fetchone()
            connection.commit()
        return {
            "audit_event_id": f"EVT-2026-{row['audit_event_id']}",
            "case_id": row["case_id"],
            "timestamp_utc": row["timestamp_utc"].isoformat(),
            "payload": row["payload"],
        }

    def get_trail(self, case_id: str) -> list[dict[str, Any]]:
        _require_psycopg()
        with psycopg.connect(self.database_url, row_factory=dict_row) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT audit_event_id, case_id, timestamp_utc, payload
                    FROM audit_events
                    WHERE case_id = %s
                    ORDER BY timestamp_utc ASC
                    """,
                    (case_id,),
                )
                rows = cursor.fetchall()
        return [
            {
                "audit_event_id": f"EVT-2026-{row['audit_event_id']}",
                "case_id": row["case_id"],
                "timestamp_utc": row["timestamp_utc"].isoformat(),
                "payload": row["payload"],
            }
            for row in rows
        ]


class PostgresNotificationRepository:
    def __init__(self, database_url: str) -> None:
        self.database_url = database_url

    def create(
        self,
        tenant_id: str,
        case_id: str,
        recipient_role: str,
        message: str,
        event_type: str,
    ) -> dict[str, Any]:
        _require_psycopg()
        with psycopg.connect(self.database_url, row_factory=dict_row) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO notifications (
                        tenant_id, case_id, recipient_role, message, event_type, status
                    )
                    VALUES (%s, %s, %s, %s, %s, 'queued_demo')
                    RETURNING notification_id, tenant_id, case_id, recipient_role,
                              message, event_type, created_at_utc, status
                    """,
                    (tenant_id, case_id, recipient_role, message, event_type),
                )
                row = cursor.fetchone()
            connection.commit()
        return self._format_notification(row)

    def list_for_tenant(self, tenant_id: str) -> list[dict[str, Any]]:
        _require_psycopg()
        with psycopg.connect(self.database_url, row_factory=dict_row) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT notification_id, tenant_id, case_id, recipient_role,
                           message, event_type, created_at_utc, status
                    FROM notifications
                    WHERE tenant_id = %s
                    ORDER BY created_at_utc ASC
                    """,
                    (tenant_id,),
                )
                rows = cursor.fetchall()
        return [self._format_notification(row) for row in rows]

    @staticmethod
    def _format_notification(row: dict[str, Any]) -> dict[str, Any]:
        return {
            "notification_id": f"NTF-{row['notification_id']}",
            "tenant_id": row["tenant_id"],
            "case_id": row["case_id"],
            "recipient_role": row["recipient_role"],
            "message": row["message"],
            "event_type": row["event_type"],
            "created_at_utc": row["created_at_utc"].isoformat(),
            "status": row["status"],
        }
