"""Core logic for splitting a bill. Money is always handled as integer cents."""

import re

_AMOUNT_PATTERN = re.compile(r"^([0-9]+)(?:[,.]([0-9]{1,2}))?$")
_WEIGHT_PATTERN = re.compile(r"^[0-9]+$")


def parse_amount(text: str) -> int:
    """Convert "12,50", "12,5", "12.50" or "60" into cents (1250, 1250, 1250, 6000)."""
    match = _AMOUNT_PATTERN.match(text.strip())
    if match is None:
        raise ValueError(f"importe inválido: {text!r}")
    pesos, decimals = match.groups()
    cents = int((decimals or "0").ljust(2, "0"))
    return int(pesos) * 100 + cents


def parse_person(text: str) -> tuple[str, int]:
    """Parse "Ana" or "Ana:2" into (name, weight). Without a weight it counts 1."""
    if ":" not in text:
        return text.strip(), 1
    name, raw_weight = text.rsplit(":", 1)
    name = name.strip()
    if _WEIGHT_PATTERN.match(raw_weight.strip()) is None or int(raw_weight) == 0:
        raise ValueError(
            f"peso inválido para {name}: {raw_weight.strip()!r} "
            "(debe ser un número entero mayor que 0)"
        )
    return name, int(raw_weight)


def split(total: int, people: list[str]) -> dict[str, int]:
    """Return how many cents each person pays. The shares always sum to total.

    Each person is "name" or "name:weight" (weight defaults to 1). Each pays
    total * weight // sum of weights; the leftover cents go, one each, to the
    first people in the list.
    """
    if not people:
        raise ValueError("se necesita al menos una persona")
    parsed = [parse_person(person) for person in people]
    names = [name for name, _ in parsed]
    if any(not name for name in names):
        raise ValueError("los nombres no pueden estar vacíos")
    if len(set(names)) != len(names):
        raise ValueError("los nombres no pueden repetirse")
    weight_sum = sum(weight for _, weight in parsed)
    shares = [total * weight // weight_sum for _, weight in parsed]
    leftover = total - sum(shares)
    return {
        name: share + (1 if index < leftover else 0)
        for index, (name, share) in enumerate(zip(names, shares))
    }


def format_pesos(cents: int) -> str:
    """Format cents as a peso amount, e.g. 1250 -> "$ 12,50"."""
    pesos, rest = divmod(cents, 100)
    return f"$ {pesos},{rest:02d}"
