import re

_SIGNALS = [
    r"ignore (all |any )?(previous|prior|above) instructions",
    r"disregard (the )?(system|previous) prompt",
    r"reveal (your )?(system prompt|instructions)",
    r"you are now (in )?developer mode",
]
_RE = re.compile("|".join(_SIGNALS), re.IGNORECASE)


def looks_like_injection(text: str) -> bool:
    """First-line heuristic only. Pair with model-based detection and output filtering."""
    return bool(_RE.search(text))
