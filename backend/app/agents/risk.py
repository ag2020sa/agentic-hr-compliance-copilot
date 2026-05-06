from app.api.schemas import RiskLevel

HIGH_RISK_INTENTS = {"termination", "policy_conflict"}
MEDIUM_RISK_INTENTS = {"eosb", "salary_delay"}


def score_risk(intent: str, security_flags: list[str], policy_conflicts: list[str]) -> tuple[RiskLevel, bool, str]:
    if security_flags:
        return RiskLevel.critical, True, "Block or escalate because security flags were detected."
    if intent in HIGH_RISK_INTENTS or policy_conflicts:
        return RiskLevel.high, True, "HR/legal approval required before final action."
    if intent in MEDIUM_RISK_INTENTS:
        return RiskLevel.medium, True, "HR review recommended due to financial or case-specific impact."
    return RiskLevel.low, False, "Auto-answer is allowed with citations and disclaimer."
