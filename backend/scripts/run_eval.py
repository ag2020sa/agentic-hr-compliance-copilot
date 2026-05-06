from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.eval.evaluation_suite import run_basic_evaluation


def main() -> None:
    report = run_basic_evaluation()
    print(report.model_dump_json(indent=2))
    if report.passed_tests != report.total_tests:
        sys.exit(1)
    if report.average_score < 1.0:
        sys.exit(1)


if __name__ == "__main__":
    main()
