from typing import Any, Dict


POLICY_SCOPE_BY_INTENT = {
    "annual_leave": "law_and_policy",
    "eosb": "law_and_policy",
    "salary_delay": "law",
    "termination": "law_and_policy",
    "policy_conflict": "law_and_policy",
    "general_hr_policy": "policy",
}


def resolve_policy_scope(intent: str, facts: Dict[str, Any]) -> Dict[str, Any]:
    text = facts.get("clean_case_text", "").lower()
    scope = POLICY_SCOPE_BY_INTENT.get(intent, "policy")

    if any(keyword in text for keyword in ["نظام العمل", "labor law", "law", "قانون"]):
        scope = "law" if intent in {"general_hr_policy", "salary_delay"} else "law_and_policy"
    elif any(keyword in text for keyword in ["سياسة الشركة", "company policy", "internal policy", "سياسة داخلية"]):
        scope = "policy" if intent in {"general_hr_policy", "salary_delay"} else "law_and_policy"

    required_source_types = {
        "law": ["law"],
        "policy": ["policy"],
        "law_and_policy": ["law", "policy"],
    }[scope]
    return {
        "policy_scope": scope,
        "required_source_types": required_source_types,
        "reason": f"Resolved from intent '{intent}' and case text signals.",
    }
