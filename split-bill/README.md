# split-bill

A small command-line tool that splits a bill among several people, with optional per-person weights, and guarantees the shares add up to the total to the cent.

## Features

- Amounts accept a comma or a dot as decimal separator, with up to 2 decimals (`12,50`, `12.5`, `60`).
- Optional weights with `Name:weight` (default weight is 1); shares are proportional to the weights.
- Leftover cents are handed out one by one to the first people in the list, so the shares always sum exactly to the total.
- Strict input validation with error messages in Spanish.
- Distinct exit codes: `0` success, `1` invalid input, `2` incorrect usage.
- Standard library only, no dependencies.

## Quick start

Requirements: Python 3. The code uses `list[str]` and `tuple[str, int]` annotations, which suggests Python 3.9 or newer (developed and tested here with 3.10).

There is no installer or package metadata; run it as a module from the `split-bill/` directory:

```
cd split-bill
python -m split_bill AMOUNT PERSON[:WEIGHT] [PERSON[:WEIGHT] ...]
```

## Usage

Equal weights, with a leftover cent going to the first person:

```
$ python -m split_bill 10 Ana Luis Eva
Ana: $ 3,34
Luis: $ 3,33
Eva: $ 3,33
```

Weights (Juan counts double):

```
$ python -m split_bill 60 Flor Juan:2 Sasha
Flor: $ 15,00
Juan: $ 30,00
Sasha: $ 15,00
```

Decimal comma:

```
$ python -m split_bill 12,50 Ana Luis
Ana: $ 6,25
Luis: $ 6,25
```

Errors go to stderr and the exit code is `1`:

```
$ python -m split_bill 10 Ana Luis:0
error: peso inválido para Luis: '0' (debe ser un número entero mayor que 0)

$ python -m split_bill abc Ana
error: importe inválido: 'abc'

$ python -m split_bill 10 Ana Ana
error: los nombres no pueden repetirse
```

Missing arguments print the usage line to stderr and exit with `2`:

```
$ python -m split_bill 10
uso: python -m split_bill IMPORTE PERSONA[:PESO] [PERSONA[:PESO] ...]
```

## Design decisions

- **Integer cents, never floats.** The amount is parsed from text straight into integer cents, so there is no floating-point rounding error.
- **Leftover distribution.** Each person gets `total * weight // sum_of_weights` cents; the remaining cents are given one each to the first people in the list. The result is deterministic and always sums to the total.
- **Strict validation.** Invalid amounts, non-integer or zero weights, empty names and duplicate names are rejected with a clear message instead of guessing.
- **Standard library only.** No third-party dependencies; tests use `unittest`.

## Running tests

From the `split-bill/` directory:

```
python -m unittest
```

## Project structure

```
split-bill/
├── split_bill/
│   ├── core.py       # amount/person parsing, split logic, formatting
│   ├── cli.py        # argument handling and exit codes
│   └── __main__.py   # entry point for `python -m split_bill`
└── test/
    ├── test_core.py
    └── test_cli.py
```

## AI-assisted workflow

The repository root also contains a Claude Code setup in `.claude/agents/`: an `orchestrator` (plans and delegates, no write tools), an `implementer`, a `tester`, a `docs-writer` and a read-only `reviewer`. A hook, `.claude/hooks/tests_only.py`, only lets the tester edit or write files (Edit/Write tools) inside `split-bill/test/`; another, `.claude/hooks/docs_only.py`, only lets the docs-writer write `.md` files inside the project and outside `.claude/`, except `CLAUDE*.md` files.
