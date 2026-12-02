"""Oxidant-limited ceiling on carbon mineralisation and a data-consistency check.

The ceiling is a mass-balance bound, not a kinetic prediction: if every mole of
H2O2 dosed were used only to mineralise the target compound, at most

    ceiling = min(1, n_H2O2 / (nu * n_compound))

of its organic carbon could reach CO2, where nu is the stoichiometric H2O2
demand (mol/mol). Real processes waste oxidant (radical scavenging, H2O2
self-decomposition, partial oxidation to stable intermediates), so measured
TOC removal should sit *below* this line. A measurement above it points to an
error in dosing, stock concentration, sampling, or the analytical method, or to
carbon loss by a route other than oxidation (adsorption, volatilisation).
"""

from __future__ import annotations

from dataclasses import dataclass

from .stoichiometry import M_H2O2, demand


@dataclass(frozen=True)
class CeilingResult:
    compound_mg_L: float
    h2o2_mg_L: float
    dose_ratio: float  # dosed H2O2 / stoichiometric H2O2 (x-fold)
    molar_ratio: float  # mol H2O2 per mol compound
    ceiling: float  # max fraction of organic carbon mineralisable, 0..1


@dataclass(frozen=True)
class CheckResult:
    observed: float  # measured fractional TOC removal, 0..1
    ceiling: float
    exceedance: float  # observed / ceiling
    consistent: bool  # observed <= ceiling * (1 + tolerance)
    message: str


def stoichiometric_h2o2_mg_L(formula: str, compound_mg_L: float, nitrogen_end: str = "ammonium") -> float:
    """H2O2 (mg/L) needed to fully mineralise ``compound_mg_L`` of the compound."""
    if compound_mg_L <= 0:
        raise ValueError("compound_mg_L must be positive.")
    return compound_mg_L * demand(formula, nitrogen_end).h2o2_mg_per_mg


def mineralisation_ceiling(
    formula: str,
    compound_mg_L: float,
    h2o2_mg_L: float,
    nitrogen_end: str = "ammonium",
) -> CeilingResult:
    if h2o2_mg_L < 0:
        raise ValueError("h2o2_mg_L cannot be negative.")
    d = demand(formula, nitrogen_end)
    needed = stoichiometric_h2o2_mg_L(formula, compound_mg_L, nitrogen_end)
    ratio = h2o2_mg_L / needed
    molar_ratio = (h2o2_mg_L / M_H2O2) / (compound_mg_L / d.molar_mass)
    return CeilingResult(
        compound_mg_L=compound_mg_L,
        h2o2_mg_L=h2o2_mg_L,
        dose_ratio=ratio,
        molar_ratio=molar_ratio,
        ceiling=min(1.0, ratio),
    )


def check_observation(
    formula: str,
    compound_mg_L: float,
    h2o2_mg_L: float,
    observed_removal: float,
    nitrogen_end: str = "ammonium",
    tolerance: float = 0.10,
) -> CheckResult:
    """Compare a measured fractional TOC removal with the oxidant ceiling.

    ``tolerance`` absorbs ordinary analytical error (default 10 % relative).
    """
    if not 0 <= observed_removal <= 1:
        raise ValueError("observed_removal must be a fraction between 0 and 1.")
    r = mineralisation_ceiling(formula, compound_mg_L, h2o2_mg_L, nitrogen_end)
    if r.ceiling == 0:
        exceed = float("inf") if observed_removal > 0 else 0.0
    else:
        exceed = observed_removal / r.ceiling
    ok = observed_removal <= r.ceiling * (1 + tolerance)
    if ok:
        msg = (
            f"Consistent: observed {observed_removal:.1%} is within the oxidant ceiling "
            f"of {r.ceiling:.1%}."
        )
    else:
        msg = (
            f"Inconsistent: observed {observed_removal:.1%} exceeds the oxidant ceiling of "
            f"{r.ceiling:.1%} by {exceed:.1f}x. Check H2O2 stock strength and dosing, "
            "sampling/dilution, the TOC method, and non-oxidative carbon losses."
        )
    return CheckResult(observed_removal, r.ceiling, exceed, ok, msg)
