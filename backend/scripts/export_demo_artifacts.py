from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from demo_runner import run_demo


PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARTIFACT_DIR = PROJECT_ROOT / "docs" / "demo_artifacts"


def run_command(command: list[str]) -> str:
    result = subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def export_artifacts() -> None:
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    generated_at = datetime.now(timezone.utc).isoformat()

    demo_output = run_demo()
    postgres_counts = run_command([
        "docker",
        "compose",
        "exec",
        "-T",
        "postgres",
        "psql",
        "-U",
        "agentic_hr",
        "-d",
        "agentic_hr",
        "-c",
        "SELECT (SELECT count(*) FROM cases) AS cases, "
        "(SELECT count(*) FROM audit_events) AS audit_events, "
        "(SELECT count(*) FROM notifications) AS notifications;",
    ])
    docker_services = run_command(["docker", "compose", "ps"])

    payload = {
        "generated_at_utc": generated_at,
        **demo_output,
    }

    (ARTIFACT_DIR / "demo_output.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (ARTIFACT_DIR / "postgres_counts.txt").write_text(postgres_counts + "\n", encoding="utf-8")
    (ARTIFACT_DIR / "docker_services.txt").write_text(docker_services + "\n", encoding="utf-8")
    (ARTIFACT_DIR / "README.md").write_text(render_readme(payload, postgres_counts, docker_services), encoding="utf-8")


def render_readme(payload: dict, postgres_counts: str, docker_services: str) -> str:
    scenarios = payload["scenarios"]
    return f"""# Demo Artifacts

Generated at: `{payload["generated_at_utc"]}`

Base URL: `{payload["base_url"]}`

Tenant ID: `{payload["tenant_id"]}`

## Scenario Summary

| Scenario | Signal |
|---|---|
| Annual leave | `{scenarios["annual_leave"]["risk_level"]}` risk, `{scenarios["annual_leave"]["case_status"]}` status, `{scenarios["annual_leave"]["citation_count"]}` citations |
| Termination approval | `{scenarios["termination_approval"]["initial_case_status"]}` to `{scenarios["termination_approval"]["approved_case_status"]}` |
| Feedback | `{scenarios["feedback"]["feedback_count"]}` feedback item, `{scenarios["feedback"]["average_feedback_rating"]}` average rating |
| Audit | `{scenarios["audit"]["audit_event_count"]}` audit events |
| Evaluation | `{scenarios["llmops_and_documents"]["evaluation"]["passed_tests"]}/{scenarios["llmops_and_documents"]["evaluation"]["total_tests"]}` passed, score `{scenarios["llmops_and_documents"]["evaluation"]["average_score"]}` |

## PostgreSQL Counts

```text
{postgres_counts}
```

## Docker Services

```text
{docker_services}
```

## Files

- `demo_output.json`: full demo runner output.
- `postgres_counts.txt`: persisted row counts from PostgreSQL.
- `docker_services.txt`: Docker Compose service status.
- `demo_report.html`: browser-friendly demo summary.
- `screenshots/demo_report.png`: screenshot of the demo summary.
- `screenshots/swagger_docs.png`: screenshot of the FastAPI Swagger docs.
"""


def main() -> None:
    try:
        export_artifacts()
    except subprocess.CalledProcessError as exc:
        print(exc.stdout)
        print(exc.stderr, file=sys.stderr)
        raise


if __name__ == "__main__":
    main()
