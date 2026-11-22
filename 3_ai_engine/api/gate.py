"""Cheap deterministic pre-filter: is a NEEDS_REVIEW payload worth an external LLM call?

It only decides whether to ask. It never labels anything: a payload that is not
escalated simply stays NEEDS_REVIEW.
"""
import json
import re
from typing import Iterator, List

MAX_SCAN_CHARS = 8192


def _compile(*patterns):
    return tuple(re.compile(p, re.IGNORECASE) for p in patterns)


_SUSPICIOUS = _compile(
    # odd characters
    r"(?<![A-Za-z])'|'(?![A-Za-z])", r'["`]', r"[<>]", r";|&&|\|\||\||\$[\(\{A-Za-z_]",
    r"%[0-9a-f]{2}", r"\.\.", r"\\", r"[{}]", r"--|/\*",
    # system paths and sensitive file names
    r"/(?:etc|bin|usr|proc|var|root|home|tmp)/",
    r"\b[a-z]:[/\\]",
    r"\.(?:ini|conf|cnf|passwd|htaccess|env|git)\b",
    r"^\s*[\w./-]+\.(?:php|asp|aspx|jsp|xml|inc)\s*$",
    # SQL boolean syntax
    r"\b(?:or|and|xor)\s+(?:\(|\d+\s*(?:[=<>]|between\b|like\b|in\b)|\d+\b"
    r"|true\b|false\b|not\b|null\b)",
    r"\b(?:having|waitfor\s+delay|benchmark\s*\(|sleep\s*\()",
)


def _iter_strings(obj) -> Iterator[str]:
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for value in obj.values():
            yield from _iter_strings(value)
    elif isinstance(obj, (list, tuple)):
        for value in obj:
            yield from _iter_strings(value)


def _values(payload: str) -> List[str]:
    try:
        data = json.loads(payload)
    except (TypeError, ValueError):
        return [payload]
    if isinstance(data, (dict, list)):
        return list(_iter_strings(data))
    return [payload]


def should_escalate(payload) -> bool:
    """True when the payload looks unusual enough to justify a Gemini call."""
    if not isinstance(payload, str) or not payload.strip():
        return False
    for value in _values(payload):
        text = value[:MAX_SCAN_CHARS]
        if any(pattern.search(text) for pattern in _SUSPICIOUS):
            return True
    return False
