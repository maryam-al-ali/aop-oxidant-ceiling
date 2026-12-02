"""Electron-balance stoichiometry for complete mineralisation by H2O2.

Method
------
Complete mineralisation converts every C to CO2 (+4), every heteroatom to a
fixed end product, and leaves H at +1 and O at -2. The electrons released are
counted from the change in oxidation state, then converted to oxidant demand:

    H2O2 + 2 H+ + 2 e-  ->  2 H2O        (2 e- per H2O2)
    O2   + 4 H+ + 4 e-  ->  2 H2O        (4 e- per O2)

For a neutral molecule C_c H_h N_n O_o S_s X_x with heteroatoms in their
reduced starting states (N -3, S -2, halogen -1):

    e- = 4c + h - 2o - x - 3n + 6s + n (N_final + 3)

so with N -> NH4+ (N_final = -3) amoxicillin C16H19N3O5S needs 70 e-,
i.e. 35 mol H2O2 per mol, and with N -> NO3- (+5) it needs 47.

Assumptions are explicit parameters so they can be changed and reported.
"""

from __future__ import annotations

from dataclasses import dataclass

from .formula import HALOGENS, molar_mass, parse_formula

M_H2O2 = 34.014  # g/mol
M_O2 = 31.998  # g/mol

NITROGEN_END_STATES = {
    "ammonium": -3,  # NH4+ / NH3 (typical for AOP mineralisation of amines/amides)
    "nitrate": +5,  # NO3-
    "dinitrogen": 0,  # N2
}


@dataclass(frozen=True)
class Demand:
    formula: str
    molar_mass: float  # g/mol
    electrons: float  # mol e- per mol compound
    h2o2_per_mol: float  # mol H2O2 per mol compound
    o2_per_mol: float  # mol O2 per mol compound (ThOD basis)
    thod_mg_per_mg: float  # mg O2 per mg compound
    h2o2_mg_per_mg: float  # mg H2O2 per mg compound
    nitrogen_end: str


def electrons_for_mineralisation(
    formula: str,
    nitrogen_end: str = "ammonium",
    n_initial: int = -3,
    s_initial: int = -2,
) -> float:
    """Electrons released per molecule on complete mineralisation."""
    if nitrogen_end not in NITROGEN_END_STATES:
        raise ValueError(
            f"nitrogen_end must be one of {sorted(NITROGEN_END_STATES)}, got {nitrogen_end!r}."
        )
    c = parse_formula(formula)
    x = sum(c[h] for h in HALOGENS)
    n_final = NITROGEN_END_STATES[nitrogen_end]
    # Average carbon oxidation state from charge neutrality.
    c_ox = (-c["H"] + 2 * c["O"] + x - n_initial * c["N"] - s_initial * c["S"] - 5 * c["P"]) / c["C"]
    electrons = (
        c["C"] * (4 - c_ox)
        + c["N"] * (n_final - n_initial)
        + c["S"] * (6 - s_initial)
    )
    # P is assumed already at +5 (phosphate); halogens stay at -1.
    if electrons <= 0:
        raise ValueError(f"Non-positive electron demand ({electrons}) for {formula!r}.")
    return electrons


def demand(formula: str, nitrogen_end: str = "ammonium") -> Demand:
    """Stoichiometric oxidant demand for complete mineralisation of one compound."""
    mw = molar_mass(formula)
    e = electrons_for_mineralisation(formula, nitrogen_end)
    h2o2 = e / 2
    o2 = e / 4
    return Demand(
        formula=formula,
        molar_mass=mw,
        electrons=e,
        h2o2_per_mol=h2o2,
        o2_per_mol=o2,
        thod_mg_per_mg=o2 * M_O2 / mw,
        h2o2_mg_per_mg=h2o2 * M_H2O2 / mw,
        nitrogen_end=nitrogen_end,
    )
