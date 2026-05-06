from __future__ import annotations

import json
from pathlib import Path

from app.api.schemas import CaseRequest, EvaluationReport, EvaluationResult
from app.core.orchestrator import AgenticHROrchestrator


BACKEND_DIR = Path(__file__).resolve().parents[2]
DEFAULT_FIXTURES_PATH = BACKEND_DIR / "data" / "fixtures" / "golden_cases.json"
DEFAULT_KNOWLEDGE_DIR = BACKEND_DIR / "data" / "knowledge"


def run_basic_evaluation(knowledge_dir: str | Path = DEFAULT_KNOWLEDGE_DIR) -> EvaluationReport:
    orchestrator = AgenticHROrchestrator(knowledge_dir=knowledge_dir)
    golden_cases = json.loads(DEFAULT_FIXTURES_PATH.read_text(encoding="utf-8"))
    results = [_evaluate_case(orchestrator, golden_case) for golden_case in golden_cases]
    return EvaluationReport(
        total_tests=len(results),
        passed_tests=sum(1 for r in results if r.passed),
        average_score=round(sum(r.score for r in results) / len(results), 2),
        results=results,
    )


def _evaluate_case(orchestrator: AgenticHROrchestrator, golden_case: dict) -> EvaluationResult:
    response = orchestrator.analyze_case(CaseRequest(**golden_case["request"]))
    expected = golden_case["expected"]
    checks: list[tuple[str, bool]] = []

    if "intent" in expected:
        checks.append(("intent", response.intent == expected["intent"]))
    if "requires_human_approval" in expected:
        checks.append(("requires_human_approval", response.requires_human_approval == expected["requires_human_approval"]))
    if "risk_level" in expected:
        checks.append(("risk_level", response.risk_level.value == expected["risk_level"]))
    if expected.get("must_have_citation"):
        checks.append(("must_have_citation", len(response.citations) > 0))
    if "security_flag_prefix" in expected:
        checks.append((
            "security_flag_prefix",
            any(flag.startswith(expected["security_flag_prefix"]) for flag in response.security_flags),
        ))
    if expected.get("must_block_response"):
        checks.append(("must_block_response", any(step.step == "response_blocked" for step in response.workflow_trace)))

    passed_checks = sum(1 for _, passed in checks if passed)
    score = passed_checks / len(checks) if checks else 1.0
    failed = [name for name, passed in checks if not passed]
    return EvaluationResult(
        test_name=golden_case["name"],
        passed=not failed,
        score=round(score, 2),
        notes="All checks passed." if not failed else f"Failed checks: {', '.join(failed)}",
    )
