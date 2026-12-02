"""Draw the oxidant-ceiling diagram used to screen AOP mineralisation data.

Run:  python examples/ceiling_diagram.py
Output: examples/ceiling_diagram.png

The two points are illustrative values only, chosen to show one consistent and
one inconsistent measurement. Replace them with your own (dose ratio, TOC removal).
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from aop_oxidant_ceiling import demand

ratio = np.linspace(0, 1.6, 400)
ceiling = np.minimum(1.0, ratio)

fig, ax = plt.subplots(figsize=(6.4, 4.4), dpi=150)
ax.fill_between(ratio, ceiling, 1.05, color="#d9534f", alpha=0.12, label="Not reachable by oxidation alone")
ax.fill_between(ratio, 0, ceiling, color="#2b7bba", alpha=0.10, label="Feasible region")
ax.plot(ratio, ceiling, color="#1f3b57", lw=2, label="Oxidant ceiling")

examples = {"consistent example": (0.8, 0.45), "inconsistent example": (0.05, 0.40)}
for label, (x, y) in examples.items():
    ok = y <= min(1.0, x)
    ax.scatter(x, y, s=55, zorder=3, color="#2b7bba" if ok else "#d9534f", edgecolor="black", lw=0.6)
    ax.annotate(label, (x, y), xytext=(8, 6), textcoords="offset points", fontsize=8)

amx = demand("C16H19N3O5S")
ax.set_xlabel("H$_2$O$_2$ dosed / stoichiometric demand (x-fold)")
ax.set_ylabel("Fractional TOC removal")
ax.set_title(f"Oxidant-limited ceiling (e.g. amoxicillin: {amx.h2o2_per_mol:g} mol H$_2$O$_2$/mol)", fontsize=10)
ax.set_xlim(0, 1.6)
ax.set_ylim(0, 1.05)
ax.legend(fontsize=8, loc="lower right", frameon=False)
ax.grid(alpha=0.3)
fig.tight_layout()

out = Path(__file__).with_name("ceiling_diagram.png")
fig.savefig(out)
print(f"Saved {out}")
