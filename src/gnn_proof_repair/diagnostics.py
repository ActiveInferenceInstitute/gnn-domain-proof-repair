"""Normalize compiler observations before presenting them to a policy."""

import re

IDENTIFIER = r"[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)*"
UNKNOWN = re.compile(
    r"(?:Unknown identifier|Unknown constant) [\x60'](" + IDENTIFIER + r")[\x60']",
    re.IGNORECASE,
)


def classify(messages: str, dependency: str) -> tuple[str, str | None]:
    unknown = UNKNOWN.search(messages)
    if unknown:
        return "unknown_name", unknown[1]
    if "type mismatch" in messages.lower():
        return "type_mismatch", dependency
    return "other_error", dependency
