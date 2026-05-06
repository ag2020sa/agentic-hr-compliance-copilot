PROMPT_REGISTRY = {
    "arabic_hr_response_v1": {
        "prompt_id": "arabic_hr_response",
        "prompt_version": "arabic_hr_response_v1",
        "language": "ar",
        "purpose": "Compose source-grounded Arabic HR compliance responses with disclaimers.",
        "template_summary": "Use citations, summarize HR action, add approval caveat for high-risk cases, and include legal disclaimer.",
        "status": "active",
    }
}

DEFAULT_DRAFTING_PROMPT_VERSION = "arabic_hr_response_v1"


def get_prompt(prompt_version: str = DEFAULT_DRAFTING_PROMPT_VERSION) -> dict:
    return PROMPT_REGISTRY[prompt_version]


def list_prompts() -> list[dict]:
    return sorted(PROMPT_REGISTRY.values(), key=lambda prompt: prompt["prompt_version"])
