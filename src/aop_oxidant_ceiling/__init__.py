"""aop-oxidant-ceiling: stoichiometric oxidant limits for H2O2-based advanced oxidation."""

from .ceiling import (
    CeilingResult,
    CheckResult,
    check_observation,
    mineralisation_ceiling,
    stoichiometric_h2o2_mg_L,
)
from .compounds import COMPOUNDS, resolve
from .formula import molar_mass, parse_formula
from .stoichiometry import Demand, demand, electrons_for_mineralisation

__version__ = "0.1.0"

__all__ = [
    "COMPOUNDS",
    "CeilingResult",
    "CheckResult",
    "Demand",
    "check_observation",
    "demand",
    "electrons_for_mineralisation",
    "mineralisation_ceiling",
    "molar_mass",
    "parse_formula",
    "resolve",
    "stoichiometric_h2o2_mg_L",
]
