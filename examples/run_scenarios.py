"""Worked example on synthetic data: optimal policy vs best base-stock policy.

Run from the repository root:  python examples/run_scenarios.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from stock_or_print import Params, solve, simulate, base_stock, optimal

COSTS = {
    "print >= original": ((100.0, 0.75), (141.42, 0.70)),
    "print <  original": ((39.81, 0.75), (49.01, 0.70)),
}
SUPPLY = {
    "healthy": (1.0, 1.0),
    "long & infrequent": (0.9, 0.1),
    "short & frequent": (0.5, 0.5),
}

for cname, levels in COSTS.items():
    for sname, (psi_h, psi_f) in SUPPLY.items():
        P = Params(levels=levels, psi_H=psi_h, psi_F=psi_f)
        _, policy = solve(P)
        opt = simulate(P, optimal(policy), runs=1500)
        bs = min(simulate(P, base_stock(S), runs=1500) for S in range(7))
        print(f"{cname:18s} {sname:18s} optimal={opt:8.1f} "
              f"base-stock={bs:8.1f} saving={100 * (bs - opt) / bs:5.1f}%")
