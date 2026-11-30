# stock-or-print

An open decision framework for critical spare parts when the regular supplier can fail and additive manufacturing (3D printing) is available as an on-demand source.

For each period it answers three questions for an operator:

1. How many original parts should I order from the regular supplier?
2. When parts break and stock runs out, how many should I print?
3. At which quality level (post-processing such as laser polishing) should I print them?

Version 0.1.0. Status: early release. Results are for small illustrative systems.

## Background

This is an independent Python re-implementation of the model in:

> Ulutan, D., İşler, Z., Kaya, B. E., Hekimoğlu, M. (2022). Optimum utilization of on-demand manufacturing and laser polishing in existence of supply disruption risk. *Manufacturing Letters*, 33, 17–28. https://doi.org/10.1016/j.mfglet.2022.07.011

The research was funded by TÜBİTAK (grant 219M243). The paper's original code was written in C++; this repository contains new code and no text or figures from the paper.

## The model

- N identical machines each hold one critical part. Each period, original parts fail with probability p0 and printed parts with a higher probability that depends on their quality level.
- The regular supplier is either healthy or disrupted. Disruption and recovery follow a two-state Markov chain (psi_H, psi_F). Orders are only possible while the supplier is healthy and arrive after one period.
- After failures, stocked original parts are used first; any shortfall is printed on demand at a chosen quality level, so machines are never left down.
- The objective is the minimum expected total cost over a finite horizon: ordering, printing and polishing, and holding cost.
- The optimal policy is found by backward induction (stochastic dynamic programming) and compared by Monte Carlo simulation with the best base-stock policy.

## Quick start

Requires Python 3.9 or later. No third-party dependencies.

```bash
pip install -e .        # or simply add the folder to PYTHONPATH
python examples/run_scenarios.py
```

```python
from stock_or_print import Params, solve, simulate, base_stock, optimal

P = Params(psi_H=0.9, psi_F=0.1)          # long, infrequent disruptions
V, policy = solve(P)
print(simulate(P, optimal(policy)))
print(min(simulate(P, base_stock(S)) for S in range(7)))
```

## Example output (synthetic parameters, N=4, T=20)

| Printing cost vs original | Supply scenario | Optimal | Best base-stock | Saving |
|---|---|---|---|---|
| Print ≥ original | Healthy | 4236.7 | 4459.4 | 5.0% |
| Print ≥ original | Long & infrequent disruptions | 4693.2 | 4771.4 | 1.6% |
| Print ≥ original | Short & frequent disruptions | 4619.4 | 4687.8 | 1.5% |
| Print < original | All three scenarios | 2304.6 | 2304.6 | 0.0% |

When printing is cheaper than the original part, the optimal policy never orders from the regular supplier and the best base-stock level is zero, so the two coincide. This matches the qualitative finding of the paper.

## Assumptions and simplifications in v0.1

- Lead time is fixed at one period.
- Inventory is capped (y_max) to keep the state space finite.
- Broken parts are replaced from original stock first.
- Printed-part costs and failure probabilities are supplied directly as parameters (defaults follow the paper's illustrative values) rather than derived from a laser-energy-density model.
- The simulation benchmark prints shortfalls at the cheapest quality level.
- Exact solution is practical only for small N; larger systems need approximation (planned).

## Roadmap

- v0.2: general lead times, a laser-energy-density reliability model, supplier-risk toolkit, faster solver.
- v1.0: documented decision framework with worked industrial examples.

## License

MIT. See LICENSE.

## Citation

If you use this software, please cite the paper above and this repository (see CITATION.cff).
