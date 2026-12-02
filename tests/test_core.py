import math

import pytest

from aop_oxidant_ceiling import (
    check_observation,
    demand,
    electrons_for_mineralisation,
    mineralisation_ceiling,
    molar_mass,
    parse_formula,
    resolve,
    stoichiometric_h2o2_mg_L,
)
from aop_oxidant_ceiling.cli import main

AMX = "C16H19N3O5S"


# --- formula -------------------------------------------------------------

def test_parse_amoxicillin():
    c = parse_formula(AMX)
    assert dict(c) == {"C": 16, "H": 19, "N": 3, "O": 5, "S": 1}


def test_parse_two_letter_elements():
    assert parse_formula("C14H11Cl2NO2")["Cl"] == 2


@pytest.mark.parametrize("bad", ["", "c16h19", "C16H19X", "C16(H2O)3", "H2O"])
def test_parse_rejects_bad_input(bad):
    with pytest.raises(ValueError):
        parse_formula(bad)


def test_molar_mass_amoxicillin():
    assert molar_mass(AMX) == pytest.approx(365.40, abs=0.05)


def test_molar_mass_amoxicillin_trihydrate():
    assert molar_mass("C16H25N3O8S") == pytest.approx(419.45, abs=0.05)


# --- stoichiometry -------------------------------------------------------

def test_amoxicillin_35_mol_h2o2_with_ammonium():
    assert demand(AMX).h2o2_per_mol == pytest.approx(35)


def test_amoxicillin_47_mol_h2o2_with_nitrate():
    assert demand(AMX, "nitrate").h2o2_per_mol == pytest.approx(47)


@pytest.mark.parametrize(
    "formula, electrons",
    [
        ("CH4", 8),          # CH4 + 2 O2 -> CO2 + 2 H2O
        ("C6H12O6", 24),     # glucose: 6 O2
        ("C6H6O", 28),       # phenol: 7 O2
        ("C2H6O", 12),       # ethanol: 3 O2
    ],
)
def test_textbook_electron_counts(formula, electrons):
    assert electrons_for_mineralisation(formula) == pytest.approx(electrons)


def test_halogen_stays_as_halide():
    # diclofenac C14H11Cl2NO2 -> 14 CO2 + 2 Cl- + NH4+: 4*14 + 11 - 4 - 2 - 3 = 58 e-
    assert electrons_for_mineralisation("C14H11Cl2NO2") == pytest.approx(58)


def test_unknown_nitrogen_end_rejected():
    with pytest.raises(ValueError):
        demand(AMX, "nitrite")


# --- ceiling -------------------------------------------------------------

def test_stoichiometric_dose_100_mg_L_amx():
    # 100 mg/L AMX -> 0.27367 mmol/L * 35 * 34.014 = 325.8 mg/L H2O2
    assert stoichiometric_h2o2_mg_L(AMX, 100) == pytest.approx(325.8, abs=0.1)


def test_ceiling_half_dose():
    r = mineralisation_ceiling(AMX, 100, stoichiometric_h2o2_mg_L(AMX, 100) / 2)
    assert r.ceiling == pytest.approx(0.5)
    assert r.molar_ratio == pytest.approx(17.5)


def test_ceiling_capped_at_one():
    assert mineralisation_ceiling(AMX, 100, 5000).ceiling == 1.0


def test_check_flags_impossible_result():
    dose = stoichiometric_h2o2_mg_L(AMX, 500) * 0.05  # 5 % of demand
    c = check_observation(AMX, 500, dose, observed_removal=0.407)
    assert not c.consistent
    assert c.exceedance == pytest.approx(0.407 / 0.05)


def test_check_accepts_plausible_result():
    c = check_observation(AMX, 100, stoichiometric_h2o2_mg_L(AMX, 100), observed_removal=0.477)
    assert c.consistent


def test_zero_dose_with_removal_is_infinite_exceedance():
    c = check_observation(AMX, 100, 0, observed_removal=0.1)
    assert math.isinf(c.exceedance) and not c.consistent


@pytest.mark.parametrize("obs", [-0.1, 1.2])
def test_observed_out_of_range(obs):
    with pytest.raises(ValueError):
        check_observation(AMX, 100, 300, obs)


# --- compounds / CLI -----------------------------------------------------

def test_resolve_name_and_formula():
    assert resolve("Amoxicillin") == AMX
    assert resolve("C6H6O") == "C6H6O"


def test_cli_demand(capsys):
    assert main(["demand", "amoxicillin"]) == 0
    assert "35 mol/mol" in capsys.readouterr().out


def test_cli_dose(capsys):
    assert main(["dose", "amoxicillin", "--conc", "100"]) == 0
    assert "325.8 mg/L" in capsys.readouterr().out


def test_cli_check_exit_code_on_inconsistency():
    assert main(["check", "amoxicillin", "--conc", "500", "--h2o2", "50", "--observed", "0.4"]) == 2


def test_cli_bad_formula_returns_error(capsys):
    assert main(["demand", "C16H19Xx"]) == 1
