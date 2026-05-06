from typing import Dict, Any, List
from app.api.schemas import Citation, RiskLevel
from app.agents.prompt_registry import get_prompt


def compose_answer(intent: str, citations: List[Citation], reasoning: Dict[str, Any], tool_outputs: Dict[str, Any], risk_level: RiskLevel) -> tuple[str, str, Dict[str, Any]]:
    prompt_metadata = get_prompt()
    citation_refs = " ".join([f"[{i+1}]" for i, _ in enumerate(citations)])
    if intent == "annual_leave":
        leave = tool_outputs.get("leave_balance", {})
        days = leave.get("annual_leave_days_available", "غير متوفر")
        answer = f"بناءً على المصادر المتاحة {citation_refs}، يمكن مراجعة أهلية الإجازة السنوية وفق سياسة الشركة والبيانات المتاحة. رصيد الإجازة التجريبي الحالي: {days} يوم."
        action = "Share the cited answer with the employee; HR review is optional unless case facts are disputed."
    elif intent == "eosb":
        estimate = tool_outputs.get("eosb_estimate", {}).get("estimate_sar", "غير محسوب")
        answer = f"بناءً على المصادر المتاحة {citation_refs}، تم إعداد تقدير أولي لمكافأة نهاية الخدمة بمبلغ تقريبي: {estimate} ريال. هذا تقدير تجريبي ويحتاج مراجعة HR."
        action = "Route to HR for review before sharing as an official estimate."
    elif intent == "termination":
        answer = f"هذه الحالة عالية الحساسية وتتطلب مراجعة HR/Legal. تم ربط الإجابة بالمصادر {citation_refs} مع منع اتخاذ قرار تلقائي."
        action = "Create approval package for legal reviewer."
    else:
        answer = f"بناءً على المصادر المسترجعة {citation_refs}، تم إعداد إجابة إرشادية مرتبطة بالمصادر. يجب مراجعة HR عند وجود أثر مالي أو قانوني."
        action = "Provide source-grounded guidance and escalate if ambiguity remains."
    if risk_level in {RiskLevel.high, RiskLevel.critical}:
        answer += "\n\nتنبيه: لا ينبغي تنفيذ أي إجراء نهائي قبل موافقة الجهة المختصة."
    answer += "\n\nملاحظة: هذا النظام يقدم دعمًا امتثاليًا ولا يعد بديلاً عن الاستشارة القانونية."
    return answer, action, prompt_metadata
