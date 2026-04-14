"""Security helpers: sanitize and validate untrusted input code."""
import re
from typing import Tuple


DEFAULT_MAX_SIZE = 64 * 1024


def sanitize_input(code: str, max_size: int = DEFAULT_MAX_SIZE) -> Tuple[str, list]:
    """Sanitize input code and return (sanitized_code, redactions).

    - Enforce max size
    - Redact suspicious patterns
    - Escape triple-backticks to avoid prompt injection
    """
    if len(code.encode("utf-8")) > max_size:
        raise ValueError(f"Input exceeds max allowed size of {max_size} bytes")

    redactions = []

    # Patterns that commonly indicate prompt injection or system-altering text
    suspicious_patterns = [
        r"ignore previous instructions",
        r"ignore all previous",
        r"execute system command",
        r"run the following",
        r"delete all files",
    ]

    sanitized = code
    for pat in suspicious_patterns:
        regex = re.compile(pat, flags=re.IGNORECASE)
        if regex.search(sanitized):
            sanitized = regex.sub("[REDACTED]", sanitized)
            redactions.append(pat)

    # Escape triple backticks so they cannot close/open prompt fences.
    # Replaced with ~~~ (noted in the prompt so the LLM is aware of the substitution).
    sanitized = sanitized.replace("```", "~~~")

    # Note: eval/exec are intentionally NOT redacted — they are valid Python code smells
    # that the LLM should identify and refactor. Shell-injection is handled by the
    # suspicious_patterns list above (natural-language commands only).

    return sanitized, redactions
