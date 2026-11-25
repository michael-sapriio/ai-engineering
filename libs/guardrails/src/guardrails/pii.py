import re

_PATTERNS = {
    "EMAIL": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "PHONE": re.compile(r"(?<!\d)(?:\+?91[- ]?)?[6-9]\d{9}(?!\d)"),
}


def redact_pii(text: str) -> str:
    """Heuristic redaction. Extend with Indian ID formats and NER before production use."""
    for label, pat in _PATTERNS.items():
        text = pat.sub(f"[{label}]", text)
    return text
