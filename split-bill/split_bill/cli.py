"""Command-line interface: python -m split_bill AMOUNT PERSON[:WEIGHT] [PERSON[:WEIGHT] ...]"""

import sys

from split_bill.core import format_pesos, parse_amount, split

USAGE = "uso: python -m split_bill IMPORTE PERSONA[:PESO] [PERSONA[:PESO] ...]"


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        total = parse_amount(argv[0])
        shares = split(total, argv[1:])
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    for person, cents in shares.items():
        print(f"{person}: {format_pesos(cents)}")
    return 0
