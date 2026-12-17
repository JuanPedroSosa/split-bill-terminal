"""Core logic for splitting a bill. Money is always handled as integer cents."""

import re

_AMOUNT_PATTERN = re.compile(r"^(\d+)(?:[,.](\d{1,2}))?$")


def parse_amount(text: str) -> int:
    """Convert "12,50", "12,5", "12.50" or "60" into cents (1250, 1250, 1250, 6000)."""
    match = _AMOUNT_PATTERN.match(text.strip())
    if match is None:
        raise ValueError(f"importe inválido: {text!r}")
    pesos, decimals = match.groups()
    cents = int((decimals or "0").ljust(2, "0"))
    return int(pesos) * 100 + cents


def split(total: int, people: list[str]) -> dict[str, int]:
    """Return how many cents each person pays: total // number of people."""
    if not people:
        raise ValueError("se necesita al menos una persona")
    if len(set(people)) != len(people):
        raise ValueError("los nombres no pueden repetirse")
    share = total // len(people)
    return {person: share for person in people}


def format_pesos(cents: int) -> str:
    """Format cents as a peso amount, e.g. 1250 -> "$ 12,50"."""
    pesos, rest = divmod(cents, 100)
    return f"$ {pesos},{rest:02d}"
