from typing import Dict, Any, List
from app.api.schemas import Citation


def reason_over_policy(intent: str, facts: Dict[str, Any], citations: List[Citation], tool_outputs: Dict[str, Any]) -> Dict[str, Any]:
    conflicts = []
    if intent in {"termination", "policy_conflict"}:
        conflicts.append("Potential legal/compliance sensitivity detected; human review is required.")
    summary = "Sources retrieved and compared against available case facts."
    return {
        "reasoning_summary": summary,
        "policy_conflicts": conflicts,
        "source_count": len(citations),
        "tool_output_keys": list(tool_outputs.keys()),
    }
