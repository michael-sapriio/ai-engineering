"""Build Qdrant payload filters from plain dictionaries.

Semantics (these match Qdrant's own):
  must      every condition must match   (AND)
  should    at least one must match      (OR)
  must_not  none may match               (NOT)

A dict maps payload key -> value. A list/tuple/set value means "any of these values".
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from qdrant_client import models


def _condition(key: str, value: Any) -> models.FieldCondition:
    if isinstance(value, list | tuple | set):
        return models.FieldCondition(key=key, match=models.MatchAny(any=list(value)))
    return models.FieldCondition(key=key, match=models.MatchValue(value=value))


def _conditions(spec: Mapping[str, Any] | None) -> list[models.FieldCondition] | None:
    if not spec:
        return None
    return [_condition(k, v) for k, v in spec.items()]


def build_filter(
    must: Mapping[str, Any] | None = None,
    should: Mapping[str, Any] | None = None,
    must_not: Mapping[str, Any] | None = None,
) -> models.Filter | None:
    """Return a Qdrant Filter, or None when no condition is given (meaning: no filtering)."""
    m, s, n = _conditions(must), _conditions(should), _conditions(must_not)
    if m is None and s is None and n is None:
        return None
    return models.Filter(must=m, should=s, must_not=n)
