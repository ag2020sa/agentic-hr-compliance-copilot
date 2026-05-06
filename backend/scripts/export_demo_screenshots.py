from __future__ import annotations

import html
import json
import shutil
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARTIFACT_DIR = PROJECT_ROOT / "docs" / "demo_artifacts"
SCREENSHOT_DIR = ARTIFACT_DIR / "screenshots"
REPORT_PATH = ARTIFACT_DIR / "demo_report.html"
BASE_URL = "http://localhost:8001"


def load_demo_output() -> dict:
    demo_output_path = ARTIFACT_DIR / "demo_output.json"
    if not demo_output_path.exists():
        raise FileNotFoundError("Run `make demo-artifacts` before exporting screenshots.")
    return json.loads(demo_output_path.read_text(encoding="utf-8"))


def render_report(payload: dict) -> str:
    scenarios = payload["scenarios"]
    annual_leave = scenarios["annual_leave"]
    termination = scenarios["termination_approval"]
    analytics = scenarios["analytics"]
    audit = scenarios["audit"]
    llmops = scenarios["llmops_and_documents"]
    notifications = scenarios["notifications"]
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Agentic HR Compliance Copilot Demo Report</title>
  <style>
    :root {{
      color-scheme: light;
      --ink: #16201c;
      --muted: #61706a;
      --line: #d9e2dd;
      --panel: #f7faf8;
      --accent: #0f766e;
      --accent-2: #9a3412;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      color: var(--ink);
      background: #ffffff;
    }}
    main {{
      width: 1180px;
      margin: 0 auto;
      padding: 44px 48px 52px;
    }}
    header {{
      display: flex;
      justify-content: space-between;
      gap: 32px;
      align-items: flex-start;
      border-bottom: 1px solid var(--line);
      padding-bottom: 24px;
      margin-bottom: 28px;
    }}
    h1 {{
      margin: 0 0 8px;
      font-size: 34px;
      line-height: 1.15;
      letter-spacing: 0;
    }}
    h2 {{
      margin: 0 0 14px;
      font-size: 17px;
      letter-spacing: 0;
    }}
    p {{
      margin: 0;
      color: var(--muted);
      font-size: 14px;
      line-height: 1.55;
    }}
    .meta {{
      min-width: 310px;
      padding: 14px 16px;
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      font-size: 13px;
      line-height: 1.7;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 16px;
      margin-bottom: 18px;
    }}
    .card {{
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 18px;
      min-height: 148px;
      background: #fff;
    }}
    .card strong {{
      display: block;
      font-size: 30px;
      line-height: 1;
      color: var(--accent);
      margin-bottom: 10px;
    }}
    .card .warning {{ color: var(--accent-2); }}
    .label {{
      color: var(--muted);
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: .08em;
      margin-bottom: 8px;
    }}
    ul {{
      margin: 0;
      padding-left: 18px;
      color: var(--muted);
      font-size: 14px;
      line-height: 1.65;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      margin-top: 8px;
      font-size: 14px;
    }}
    th, td {{
      text-align: left;
      border-bottom: 1px solid var(--line);
      padding: 11px 8px;
      vertical-align: top;
    }}
    th {{
      color: var(--muted);
      font-weight: 600;
      background: var(--panel);
    }}
    code {{
      font-family: "SFMono-Regular", Consolas, monospace;
      font-size: 12px;
      background: #eef4f1;
      padding: 2px 5px;
      border-radius: 4px;
    }}
  </style>
</head>
<body>
  <main>
    <header>
      <section>
        <h1>Agentic HR Compliance Copilot</h1>
        <p>Arabic-first, source-grounded, audit-ready HR compliance workflow with PostgreSQL persistence, human approval, analytics, LLMOps metadata, and CI smoke tests.</p>
      </section>
      <aside class="meta">
        <div><b>Generated:</b> {html.escape(payload["generated_at_utc"])}</div>
        <div><b>Base URL:</b> {html.escape(payload["base_url"])}</div>
        <div><b>Tenant:</b> {html.escape(payload["tenant_id"])}</div>
      </aside>
    </header>

    <section class="grid">
      <article class="card">
        <div class="label">Annual Leave</div>
        <strong>{html.escape(annual_leave["risk_level"])}</strong>
        <p>Status: <code>{html.escape(annual_leave["case_status"])}</code></p>
        <p>Citations: {annual_leave["citation_count"]}</p>
      </article>
      <article class="card">
        <div class="label">Termination Approval</div>
        <strong class="warning">{html.escape(termination["initial_risk_level"])}</strong>
        <p><code>{html.escape(termination["initial_case_status"])}</code> to <code>{html.escape(termination["approved_case_status"])}</code></p>
        <p>Human approval after decision: {termination["requires_human_approval_after_decision"]}</p>
      </article>
      <article class="card">
        <div class="label">Golden Evaluation</div>
        <strong>{llmops["evaluation"]["passed_tests"]}/{llmops["evaluation"]["total_tests"]}</strong>
        <p>Average score: {llmops["evaluation"]["average_score"]}</p>
        <p>Active prompt: <code>{html.escape(llmops["active_prompt_version"])}</code></p>
      </article>
    </section>

    <section class="grid">
      <article class="card">
        <h2>Audit Trail</h2>
        <ul>
          <li>{audit["audit_event_count"]} audit events</li>
          {"".join(f"<li><code>{html.escape(event_type)}</code></li>" for event_type in audit["event_types"])}
        </ul>
      </article>
      <article class="card">
        <h2>Analytics</h2>
        <ul>
          <li>Total cases: {analytics["total_cases"]}</li>
          <li>Feedback average: {analytics["feedback_metrics"]["average_rating"]}</li>
          <li>Avg latency: {analytics["usage_metrics"]["average_analysis_latency_ms"]} ms</li>
        </ul>
      </article>
      <article class="card">
        <h2>Notifications</h2>
        <ul>
          <li>{notifications["notification_count"]} queued notifications</li>
          {"".join(f"<li><code>{html.escape(event_type)}</code></li>" for event_type in notifications["event_types"])}
        </ul>
      </article>
    </section>

    <section>
      <h2>Scenario Table</h2>
      <table>
        <thead>
          <tr><th>Scenario</th><th>Case ID</th><th>Key Signal</th><th>Governance Value</th></tr>
        </thead>
        <tbody>
          <tr>
            <td>Annual Leave</td>
            <td><code>{html.escape(annual_leave["case_id"])}</code></td>
            <td>Low-risk grounded answer with {annual_leave["citation_count"]} citations</td>
            <td>Source-grounded employee self-service</td>
          </tr>
          <tr>
            <td>Termination Approval</td>
            <td><code>{html.escape(termination["case_id"])}</code></td>
            <td>Legal approval moves case to <code>{html.escape(termination["approved_case_status"])}</code></td>
            <td>Human-in-the-loop control for risky HR actions</td>
          </tr>
          <tr>
            <td>Feedback + Improve</td>
            <td><code>{html.escape(termination["case_id"])}</code></td>
            <td>Feedback count {scenarios["feedback"]["feedback_count"]}, average {scenarios["feedback"]["average_feedback_rating"]}</td>
            <td>Closed-loop quality signal</td>
          </tr>
        </tbody>
      </table>
    </section>
  </main>
</body>
</html>
"""


def chrome_binary() -> str:
    for candidate in ("google-chrome", "chromium", "chromium-browser"):
        path = shutil.which(candidate)
        if path:
            return path
    raise FileNotFoundError("No Chrome/Chromium binary found for screenshot export.")


def capture_screenshot(url: str, output_path: Path, width: int = 1440, height: int = 1000) -> None:
    command = [
        chrome_binary(),
        "--headless",
        "--no-sandbox",
        "--disable-gpu",
        "--run-all-compositor-stages-before-draw",
        "--virtual-time-budget=5000",
        f"--window-size={width},{height}",
        f"--screenshot={output_path}",
        url,
    ]
    subprocess.run(command, check=True, cwd=PROJECT_ROOT)


def main() -> None:
    payload = load_demo_output()
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(render_report(payload), encoding="utf-8")
    capture_screenshot(REPORT_PATH.resolve().as_uri(), SCREENSHOT_DIR / "demo_report.png")
    capture_screenshot(f"{BASE_URL}/docs", SCREENSHOT_DIR / "swagger_docs.png", width=1440, height=1100)


if __name__ == "__main__":
    main()
