"""Dial allowlist. Every outbound call must pass through assert_dialable()."""

import re

ALLOWED_NUMBERS = frozenset({"+18054398008"})

_E164 = re.compile(r"^\+[1-9]\d{6,14}$")


class DialNotAllowed(Exception):
    pass


def normalize(number: str) -> str:
    """Strip common formatting; result must be E.164 or an error is raised."""
    cleaned = re.sub(r"[\s().-]", "", number or "")
    if not _E164.match(cleaned):
        raise DialNotAllowed(f"Not a valid E.164 number: {number!r}")
    return cleaned


def assert_dialable(number: str) -> str:
    """Return the normalized number if allowed, otherwise raise."""
    cleaned = normalize(number)
    if cleaned not in ALLOWED_NUMBERS:
        raise DialNotAllowed(f"Refusing to dial {cleaned}: not on the allowlist")
    return cleaned
