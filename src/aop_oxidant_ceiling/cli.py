"""Command-line interface: ``aop-ceiling demand | dose | ceiling | check``."""

from __future__ import annotations

import argparse
import sys

from . import __version__
from .ceiling import check_observation, mineralisation_ceiling, stoichiometric_h2o2_mg_L
from .compounds import resolve
from .stoichiometry import NITROGEN_END_STATES, demand


def _add_common(p: argparse.ArgumentParser) -> None:
    p.add_argument("compound", help="compound name (e.g. amoxicillin) or flat formula (e.g. C16H19N3O5S)")
    p.add_argument(
        "--nitrogen",
        choices=sorted(NITROGEN_END_STATES),
        default="ammonium",
        help="end product assumed for N (default: ammonium)",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="aop-ceiling",
        description="Stoichiometric H2O2 demand and oxidant-limited mineralisation ceiling.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("demand", help="H2O2 and O2 demand for complete mineralisation")
    _add_common(p)

    p = sub.add_parser("dose", help="H2O2 dose (mg/L) for a multiple of stoichiometric demand")
    _add_common(p)
    p.add_argument("--conc", type=float, required=True, help="compound concentration, mg/L")
    p.add_argument("--multiple", type=float, default=1.0, help="x-fold stoichiometric (default 1)")

    p = sub.add_parser("ceiling", help="max fraction of carbon mineralisable with a given H2O2 dose")
    _add_common(p)
    p.add_argument("--conc", type=float, required=True, help="compound concentration, mg/L")
    p.add_argument("--h2o2", type=float, required=True, help="total H2O2 dosed, mg/L")

    p = sub.add_parser("check", help="test a measured TOC removal against the ceiling")
    _add_common(p)
    p.add_argument("--conc", type=float, required=True, help="compound concentration, mg/L")
    p.add_argument("--h2o2", type=float, required=True, help="total H2O2 dosed, mg/L")
    p.add_argument("--observed", type=float, required=True, help="measured TOC removal, fraction 0-1")
    p.add_argument("--tolerance", type=float, default=0.10, help="relative tolerance (default 0.10)")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    formula = resolve(args.compound)
    try:
        if args.command == "demand":
            d = demand(formula, args.nitrogen)
            print(f"Formula            {d.formula}")
            print(f"Molar mass         {d.molar_mass:.2f} g/mol")
            print(f"N end product      {d.nitrogen_end}")
            print(f"Electrons          {d.electrons:g} mol e-/mol")
            print(f"H2O2 demand        {d.h2o2_per_mol:g} mol/mol  ({d.h2o2_mg_per_mg:.3f} mg/mg)")
            print(f"ThOD               {d.o2_per_mol:g} mol O2/mol  ({d.thod_mg_per_mg:.3f} mg O2/mg)")
        elif args.command == "dose":
            mg = stoichiometric_h2o2_mg_L(formula, args.conc, args.nitrogen) * args.multiple
            print(f"{mg:.1f} mg/L H2O2 ({args.multiple:g}x stoichiometric for {args.conc:g} mg/L {formula})")
        elif args.command == "ceiling":
            r = mineralisation_ceiling(formula, args.conc, args.h2o2, args.nitrogen)
            print(f"Dose ratio         {r.dose_ratio:.3f}x stoichiometric")
            print(f"Molar ratio        {r.molar_ratio:.2f} mol H2O2/mol")
            print(f"Ceiling            {r.ceiling:.1%} of organic carbon")
        elif args.command == "check":
            c = check_observation(formula, args.conc, args.h2o2, args.observed, args.nitrogen, args.tolerance)
            print(c.message)
            return 0 if c.consistent else 2
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
