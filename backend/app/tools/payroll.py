from typing import Dict, Any

LEAVE_BALANCES = {
    "E-1001": {"annual_leave_days_available": 18, "carried_over_days": 3}
}


def get_leave_balance(employee_id: str | None) -> Dict[str, Any]:
    if not employee_id:
        return {"status": "missing_employee_id"}
    return LEAVE_BALANCES.get(employee_id, {"annual_leave_days_available": 0, "carried_over_days": 0})


def estimate_eosb(basic_salary: float, years_of_service: float) -> Dict[str, Any]:
    """Demo-only EOSB estimate. Not legal advice."""
    first_five = min(years_of_service, 5)
    remaining = max(years_of_service - 5, 0)
    estimate = (first_five * 0.5 * basic_salary) + (remaining * 1.0 * basic_salary)
    return {
        "estimate_sar": round(estimate, 2),
        "assumptions": [
            "Demo formula for portfolio use only",
            "Excludes final deductions, unpaid leave, contract nuances, and legal review",
        ],
        "requires_hr_review": True,
    }
