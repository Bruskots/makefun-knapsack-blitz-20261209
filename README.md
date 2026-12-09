# 0/1 Knapsack Blitz — Fastest Exact Solver

[![0/1 Knapsack Blitz](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Bruskots/makefun-knapsack-blitz-20261209/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Bruskots/makefun-knapsack-blitz-20261209/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

A [make.fun](https://make.fun/competitions/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) entry for **0/1 Knapsack Blitz: Fastest Solver Wins** — an exact 0/1 knapsack solver in Python 3.13 (standard library only, no network) that answers every hidden case correctly and as fast as possible.

## What it does

`main.py` reads a batch of knapsack cases from `/input/<id>.in` and writes one maximum-total-value answer per case to `/output/<id>.out`. Input format: first line `T`, then per case a line `N W` followed by `N` lines of `weight value`.

Per case it picks the cheapest exact method the bounds allow:

- everything usable fits → sum of values;
- `n × W` small → DP over capacities;
- `n × total-value` small → DP over values;
- `n ≤ 30` → meet in the middle with dominance pruning;
- otherwise → Pareto-frontier DP (safety net, unreachable under the stated bounds).

Before that it filters out unusable items (weight over `W`, zero value). (A cross-item dominance prune would be wrong here — two items can both belong to the optimum even when one looks better — so none is applied.) The DP steps use tight list-comprehension slice assignments instead of per-capacity Python loops, and the whole batch is parsed with one C-level integer split.

## Run it

```sh
python3 main.py
# reads $MAKEFUN_INPUT_DIR (default /input), writes $MAKEFUN_OUTPUT_DIR (default /output)
```

## License

MIT — see [LICENSE](LICENSE).
