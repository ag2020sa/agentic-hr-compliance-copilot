from typing import Dict, Any

EMPLOYEES = {
    "E-1001": {
        "employee_id": "E-1001",
        "name": "Demo Employee",
        "department": "Operations",
        "contract_type": "full_time",
        "years_of_service": 3,
        "basic_salary": 12000,
    }
}


def get_employee_profile(employee_id: str | None) -> Dict[str, Any]:
    if not employee_id:
        return {"status": "missing_employee_id"}
    return EMPLOYEES.get(employee_id, {"status": "not_found", "employee_id": employee_id})


def get_employee_contract(employee_id: str | None) -> Dict[str, Any]:
    profile = get_employee_profile(employee_id)
    if profile.get("status"):
        return profile
    return {
        "employee_id": employee_id,
        "contract_type": profile["contract_type"],
        "years_of_service": profile["years_of_service"],
        "basic_salary": profile["basic_salary"],
        "contract_status": "active",
    }
