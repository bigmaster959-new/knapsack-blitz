# 0/1 Knapsack Blitz — Fastest Exact Solver

[![0/1 Knapsack Blitz: Fastest Exact Solver Wins](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/bigmaster959-new/knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/bigmaster959-new/knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

A fast exact 0/1 knapsack solver in Python 3.13 (standard library only),
written for the [0/1 Knapsack Blitz](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
bounty on make.fun.

## How it works

`main.py` reads a batch of cases from `/input/<id>.in` and writes one
optimal value per case to `/output/<id>.out`.

For each case it picks the cheapest exact method the case's bounds allow:

| Case shape | Method |
|---|---|
| every usable item fits | sum of values |
| n × W ≤ 2,000,000 | DP over capacities |
| n × total value ≤ 2,000,000 | DP over values |
| n ≤ 30 | meet in the middle |
| otherwise (should not occur) | Pareto-frontier DP |

Only overweight and zero-value items are dropped — both provably never
part of an optimum. No item is pruned by weight/value dominance (that is
unsound for 0/1 knapsack: a dominated item can still belong to the optimum
together with its dominator).

Speed: input is parsed with a single `map(int, bytes.split())`; the dense
DPs run their inner loop as a list comprehension over zipped slices
(C-level iteration, no per-element Python loop).

## Verification

- All 4 public examples match the reference outputs exactly.
- 666 randomized cases verified against independent textbook DPs,
  brute force, and a Pareto-frontier reference: 0 mismatches.
- Timing on this machine (grader is slower; caps are per test):
  practice-like 20 cases 0.16s (cap 1.6s), N=150/W=8000 0.15s (cap 1.6s),
  N=20000/W=60 0.02s (cap 1.6s), MITM N=30 0.11s (cap 1.6s),
  N=500 value-kind 0.13s (cap 1.6s), 1500 small cases 0.03s (cap 1.5s).
- Official `grade-local` (process driver): 100/100 points, all 4 public
  examples pass (25/25 each).

## License

MIT — see [LICENSE](LICENSE).
