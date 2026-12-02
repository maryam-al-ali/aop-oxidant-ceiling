"""A small library of pharmaceutical micropollutants common in AOP studies.

Formulas are for the neutral, anhydrous parent compound. Salts and hydrates
change the molar mass: pass the full flat formula instead (e.g. amoxicillin
trihydrate = C16H25N3O8S).
"""

COMPOUNDS: dict[str, str] = {
    "amoxicillin": "C16H19N3O5S",
    "ampicillin": "C16H19N3O4S",
    "carbamazepine": "C15H12N2O",
    "ciprofloxacin": "C17H18FN3O3",
    "diclofenac": "C14H11Cl2NO2",
    "ibuprofen": "C13H18O2",
    "paracetamol": "C8H9NO2",
    "sulfamethoxazole": "C10H11N3O3S",
    "tetracycline": "C22H24N2O8",
    "phenol": "C6H6O",
}


def resolve(name_or_formula: str) -> str:
    """Return a formula for a known compound name, or the input if it is a formula."""
    key = name_or_formula.strip().lower()
    return COMPOUNDS.get(key, name_or_formula.strip())
