from app.api.schemas import UserRole

ROLE_ALLOWED_ACTIONS = {
    UserRole.employee: {"ask_general_case", "view_self_service_answer"},
    UserRole.hr_specialist: {"ask_general_case", "view_case", "draft_memo", "request_approval"},
    UserRole.manager: {"ask_general_case", "approve_team_case"},
    UserRole.compliance_officer: {"ask_general_case", "view_policy_conflict", "view_audit"},
    UserRole.legal_reviewer: {"ask_general_case", "legal_review", "view_audit"},
}


def has_action(role: UserRole, action: str) -> bool:
    return action in ROLE_ALLOWED_ACTIONS.get(role, set())
