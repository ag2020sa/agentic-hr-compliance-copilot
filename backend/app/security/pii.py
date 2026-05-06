import re

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?:\+?966|0)?5\d{8}")
NATIONAL_ID_LIKE_RE = re.compile(r"\b[12]\d{9}\b")


def redact_pii(text: str) -> str:
    """Redact simple PII patterns for portfolio/demo use."""
    text = EMAIL_RE.sub("[REDACTED_EMAIL]", text)
    text = PHONE_RE.sub("[REDACTED_PHONE]", text)
    text = NATIONAL_ID_LIKE_RE.sub("[REDACTED_ID]", text)
    return text
