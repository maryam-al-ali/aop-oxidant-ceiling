# aop-oxidant-ceiling

[![tests](https://github.com/maryam-al-ali/aop-oxidant-ceiling/actions/workflows/tests.yml/badge.svg)](https://github.com/maryam-al-ali/aop-oxidant-ceiling/actions/workflows/tests.yml)
![python](https://img.shields.io/badge/python-3.10%2B-blue) ![license](https://img.shields.io/badge/license-MIT-green)

**A mass-balance check for H₂O₂-based advanced oxidation (photo-Fenton, UV/H₂O₂, Fenton) experiments.**

It computes how much H₂O₂ a target organic compound needs for full mineralisation and the highest TOC removal the dosed H₂O₂ could support. It then flags measured TOC removals that are above that limit. Such results cannot come from oxidation alone, so they usually point to a dosing, analytical or sampling problem.

![Oxidant ceiling diagram](examples/ceiling_diagram.png)

## Why this exists

Papers on AOP treatment of pharmaceuticals often report TOC/COD removal without checking it against how much oxidant was actually dosed. If the reported mineralisation is more than the dosed H₂O₂ could produce, the result is physically inconsistent. Possible causes include an H₂O₂ stock weaker or stronger than its label, a dosing error, sample dilution, TOC instrument drift, or carbon leaving the solution without being oxidised (adsorption on the catalyst, volatilisation).

I built this tool while re-analysing my BSc thesis on photo-Fenton degradation of amoxicillin with an Fe₂O₃ catalyst and UV-C/H₂O₂. Organising the results around the H₂O₂ : compound molar ratio, rather than catalyst loading or reaction time, turned out to explain the data. Checking every run against the oxidant ceiling showed that one run's measured removal could not be reconciled with its dose. *No thesis data is included in this repository.*

## Method

Complete mineralisation is treated as an electron transfer. Every carbon ends as CO₂ (+4), and each heteroatom goes to a fixed end product:

| Element | Assumed start | Assumed end |
|---|---|---|
| C | from charge balance | CO₂ (+4) |
| N | −3 (amine/amide) | NH₄⁺ (−3) **default**, NO₃⁻ (+5) or N₂ (0) |
| S | −2 (thioether/thiol) | SO₄²⁻ (+6) |
| F, Cl, Br, I | −1 | halide (−1) |
| P | +5 | phosphate (+5) |

For a neutral molecule CcHhNnOoSsXx, the electrons released are

```
e⁻ = 4c + h − 2o − x − 3n + 6s + n·(N_end + 3)
```

H₂O₂ accepts 2 e⁻ (H₂O₂ + 2H⁺ + 2e⁻ → 2H₂O), so the stoichiometric demand is ν = e⁻/2 mol H₂O₂ per mol. For **amoxicillin** (C₁₆H₁₉N₃O₅S) this gives **ν = 35** with N → NH₄⁺, or 47 with N → NO₃⁻.

The **oxidant ceiling** is the largest fraction of organic carbon the dose could mineralise if every H₂O₂ molecule went into the target compound:

```
ceiling = min(1, n_H2O2 / (ν · n_compound))
```

Real systems waste oxidant through radical scavenging, H₂O₂ self-decomposition and stable intermediates, so measured removal should sit **below** this line. By default, a measurement more than 10% (relative) above it is flagged.

## Install

```bash
git clone https://github.com/maryam-al-ali/aop-oxidant-ceiling.git
cd aop-oxidant-ceiling
pip install -e ".[dev]"
```

No runtime dependencies. Python ≥ 3.10.

## Command line

```bash
$ aop-ceiling demand amoxicillin
Formula            C16H19N3O5S
Molar mass         365.40 g/mol
N end product      ammonium
Electrons          70 mol e-/mol
H2O2 demand        35 mol/mol  (3.258 mg/mg)
ThOD               17.5 mol O2/mol  (1.532 mg O2/mg)

$ aop-ceiling dose amoxicillin --conc 100 --multiple 2
651.6 mg/L H2O2 (2x stoichiometric for 100 mg/L C16H19N3O5S)

$ aop-ceiling check amoxicillin --conc 500 --h2o2 50 --observed 0.40
Inconsistent: observed 40.0% exceeds the oxidant ceiling of 3.1% by 13.0x. ...
```

`check` exits with code 2 for an inconsistent result, so it can be used in batch scripts. Any flat formula works in place of a name (`aop-ceiling demand C14H11Cl2NO2`). Built-in names: amoxicillin, ampicillin, carbamazepine, ciprofloxacin, diclofenac, ibuprofen, paracetamol, sulfamethoxazole, tetracycline, phenol.

## Python

```python
from aop_oxidant_ceiling import demand, mineralisation_ceiling, check_observation

demand("C16H19N3O5S").h2o2_per_mol                       # 35.0
mineralisation_ceiling("C16H19N3O5S", 100, 162.9).ceiling  # 0.50
check_observation("C16H19N3O5S", 500, 50, 0.40).consistent # False
```

## Tests

```bash
pytest
```

The tests check textbook oxidant demands (methane, glucose, phenol, ethanol), the 35/47 mol/mol values for amoxicillin, halogen handling, the ceiling logic and the CLI. They run on every push through GitHub Actions.

## Limitations

- **Upper bound only.** The ceiling says what is *impossible*, not what to expect. A result below the line can still be wrong.
- **Single target compound.** Background organic matter, buffers and other solutes also consume oxidant, which lowers the true ceiling further, so the check stays conservative.
- **Oxidation-state assumptions.** N is assumed to start at −3 and S at −2. Nitro groups, sulfonamides with oxidised S, and similar groups need a hand-checked electron count.
- **Hydrates and salts** change the molar mass. Pass the full flat formula (amoxicillin trihydrate = `C16H25N3O8S`).
- **Dissolved O₂** can also act as an oxidant in some AOPs and is not counted.
- **Stock strength.** The result depends on the *actual* H₂O₂ concentration. Titrate the stock (KMnO₄ or iodometric) instead of trusting the label.

## Citation

If this is useful in your work, please cite it using the metadata in [`CITATION.cff`](CITATION.cff).

## Author

**Maryam Al-Ali**, BSc Chemical Engineering (Al-Balqa Applied University, Jordan). Interests: advanced oxidation, pharmaceutical wastewater, data-driven process analysis.
[LinkedIn](https://www.linkedin.com/in/maryam-al-ali-8b1a47243)

## License

MIT, see [LICENSE](LICENSE).
