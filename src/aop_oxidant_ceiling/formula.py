"""Molecular-formula parsing and molar mass.

Only the elements that matter for organic micropollutants are supported.
Atomic weights: IUPAC 2021 conventional values.
"""

from __future__ import annotations

import re
from collections import Counter

ATOMIC_WEIGHTS: dict[str, float] = {
    "C": 12.011,
    "H": 1.008,
    "N": 14.007,
    "O": 15.999,
    "S": 32.06,
    "P": 30.974,
    "F": 18.998,
    "Cl": 35.45,
    "Br": 79.904,
    "I": 126.90,
}

HALOGENS = ("F", "Cl", "Br", "I")

_TOKEN = re.compile(r"([A-Z][a-z]?)(\d*)")


def parse_formula(formula: str) -> Counter:
    """Parse a flat molecular formula such as ``C16H19N3O5S`` into element counts.

    Parentheses and hydrate dots are not supported; write the formula out flat
    (e.g. amoxicillin trihydrate = ``C16H25N3O8S``).
    """
    formula = formula.strip()
    if not formula:
        raise ValueError("Empty formula.")
    pos = 0
    counts: Counter = Counter()
    for match in _TOKEN.finditer(formula):
        if match.start() != pos:
            raise ValueError(f"Cannot parse formula {formula!r} near position {pos}.")
        element, number = match.group(1), match.group(2)
        if element not in ATOMIC_WEIGHTS:
            raise ValueError(f"Unsupported element {element!r} in {formula!r}.")
        counts[element] += int(number) if number else 1
        pos = match.end()
    if pos != len(formula):
        raise ValueError(f"Cannot parse formula {formula!r} near position {pos}.")
    if counts["C"] == 0:
        raise ValueError("Formula must contain carbon (organic compound).")
    return counts


def molar_mass(formula: str) -> float:
    """Molar mass in g/mol."""
    counts = parse_formula(formula)
    return sum(ATOMIC_WEIGHTS[el] * n for el, n in counts.items())
