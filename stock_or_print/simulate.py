"""Monte Carlo comparison of the optimal policy with a base-stock policy."""
import random
from .model import Params


def simulate(P: Params, order_rule, runs=2000, seed=1):
    """order_rule(t, pipeline, inventory, machines, supply_state) -> order qty.
    Shortfalls are printed at the cheapest quality level. Returns mean cost."""
    rng = random.Random(seed)
    v = len(P.levels)
    fp = [P.p0] + [l[1] for l in P.levels]
    total = 0.0
    for _ in range(runs):
        q_prev, y, s = 0, 0, 0
        m = [P.N] + [0] * v
        cost = 0.0
        for t in range(1, P.T + 1):
            y = min(y + q_prev, P.y_max)
            q = order_rule(t, q_prev, y, tuple(m), s) if s == 0 else 0
            q = max(0, min(q, P.y_max - y))
            cost += P.c_o * q
            d = [sum(rng.random() < fp[i] for _ in range(m[i])) for i in range(v + 1)]
            D = sum(d); use = min(y, D); short = D - use
            cost += P.levels[0][0] * short + P.h * max(y - D, 0)
            m = [m[0] - d[0] + use, m[1] - d[1] + short] + [m[i] - d[i] for i in range(2, v + 1)]
            y -= use
            pH = P.psi_H if s == 0 else P.psi_F
            s = 0 if rng.random() < pH else 1
            q_prev = q
        total += cost
    return total / runs


def base_stock(S):
    return lambda t, qp, y, m, s: max(S - y, 0)


def optimal(pol):
    return lambda t, qp, y, m, s: pol[(t, qp, y, m, s)]
