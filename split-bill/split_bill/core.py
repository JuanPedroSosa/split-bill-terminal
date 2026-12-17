"""Core logic for splitting a bill. Money is always handled as integer cents."""

import re

_AMOUNT_PATTERN = re.compile(r"^([0-9]+)(?:[,.]([0-9]{1,2}))?$")


def parse_amount(text: str) -> int:
    """Convert "12,50", "12,5", "12.50" or "60" into cents (1250, 1250, 1250, 6000)."""
    match = _AMOUNT_PATTERN.match(text.strip())
    if match is None:
        raise ValueError(f"importe inválido: {text!r}")
    pesos, decimals = match.groups()
    cents = int((decimals or "0").ljust(2, "0"))
    return int(pesos) * 100 + cents


def split(total: int, people: list[str]) -> dict[str, int]:
    """Return how many cents each person pays. The shares always sum to total.

    Each person pays total // number of people; the leftover cents go, one each,
    to the first people in the list.
    """
    if not people:
        raise ValueError("se necesita al menos una persona")
    names = [person.strip() for person in people]
    if any(not name for name in names):
        raise ValueError("los nombres no pueden estar vacíos")
    if len(set(names)) != len(names):
        raise ValueError("los nombres no pueden repetirse")
    share, leftover = divmod(total, len(names))
    return {
        name: share + (1 if index < leftover else 0)
        for index, name in enumerate(names)
    }


def format_pesos(cents: int) -> str:
    """Format cents as a peso amount, e.g. 1250 -> "$ 12,50"."""
    pesos, rest = divmod(cents, 100)
    return f"$ {pesos},{rest:02d}"
