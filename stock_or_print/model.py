"""Finite-horizon stock-or-print model.

Re-implementation (v0.1) of the decision problem in Ulutan, Isler, Kaya and
Hekimoglu (2022), Manufacturing Letters 33: 17-28. Code written independently;
see README for assumptions that differ from or simplify the paper.
"""
from dataclasses import dataclass
from itertools import product
from math import comb


@dataclass
class Params:
    N: int = 4                      # identical machines, one critical part each
    T: int = 20                     # planning horizon (periods)
    c_o: float = 100.0              # unit cost, original part supplier (OPS)
    p0: float = 0.5                 # per-period failure prob., original part
    # printed quality levels: (unit print+polish cost, failure prob.)
    levels: tuple = ((100.0, 0.75), (141.42, 0.70))
    h: float = 0.25                 # holding cost per original part per period
    psi_H: float = 1.0              # P(supplier stays healthy next period)
    psi_F: float = 1.0              # P(supplier recovers next period)
    alpha: float = 1.0              # discount factor
    y_max: int = 8                  # inventory cap (state-space bound)


def _pmf(n, p):
    return [comb(n, k) * p**k * (1 - p)**(n - k) for k in range(n + 1)]


def solve(P: Params):
    """Backward induction. Returns (value, policy) dicts keyed by
    (t, pipeline, inventory, machine_config, supply_state)."""
    v = len(P.levels)
    fp = [P.p0] + [l[1] for l in P.levels]
    cp = [l[0] for l in P.levels]
    cfgs = [c for c in product(range(P.N + 1), repeat=v + 1) if sum(c) == P.N]
    pmf = {(n, i): _pmf(n, fp[i]) for n in range(P.N + 1) for i in range(v + 1)}
    splits = {k: [s for s in product(range(k + 1), repeat=v) if sum(s) == k]
              for k in range(P.N + 1)}
    V, pol = {}, {}

    def nxt(t, q, y, m, s):
        if t > P.T:
            return 0.0
        pH = P.psi_H if s == 0 else P.psi_F
        return pH * V[(t, q, y, m, 0)] + (1 - pH) * V[(t, q, y, m, 1)]

    for t in range(P.T, 0, -1):
        for qp, y, m, s in product(range(P.N + 1), range(P.y_max + 1), cfgs, (0, 1)):
            yy = min(y + qp, P.y_max)               # delivery (lead time 1)
            best, bq = None, 0
            for q in (range(P.N + 1) if s == 0 else [0]):
                if yy + q > P.y_max:
                    break
                exp = 0.0
                for d in product(*[range(m[i] + 1) for i in range(v + 1)]):
                    pr = 1.0
                    for i in range(v + 1):
                        pr *= pmf[(m[i], i)][d[i]]
                    if pr < 1e-12:
                        continue
                    D = sum(d); use = min(yy, D); short = D - use
                    g_best = None
                    for sp in splits[short]:        # print exactly the shortfall
                        nm = (m[0] - d[0] + use,) + tuple(
                            m[i] - d[i] + sp[i - 1] for i in range(1, v + 1))
                        g = (sum(cp[i] * sp[i] for i in range(v))
                             + P.h * max(yy - D, 0)
                             + P.alpha * nxt(t + 1, q, yy - use, nm, s))
                        if g_best is None or g < g_best:
                            g_best = g
                    exp += pr * g_best
                val = P.c_o * q + exp
                if best is None or val < best - 1e-9:
                    best, bq = val, q
            V[(t, qp, y, m, s)] = best
            pol[(t, qp, y, m, s)] = bq
    return V, pol
