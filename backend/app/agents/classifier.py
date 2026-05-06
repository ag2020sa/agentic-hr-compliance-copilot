from typing import Dict

INTENT_KEYWORDS = {
    "annual_leave": ["leave", "vacation", "annual", "إجاز", "رصيد"],
    "eosb": ["eosb", "end of service", "مكافأة", "نهاية الخدمة"],
    "salary_delay": ["salary", "delay", "راتب", "تأخر"],
    "termination": ["termination", "dismissal", "إنهاء", "فصل"],
    "policy_conflict": ["conflict", "تعارض"],
}


def classify_intent(text: str) -> Dict[str, str]:
    lowered = text.lower()
    for intent, keywords in INTENT_KEYWORDS.items():
        if any(k.lower() in lowered for k in keywords):
            return {"intent": intent, "confidence": "medium"}
    return {"intent": "general_hr_policy", "confidence": "low"}
