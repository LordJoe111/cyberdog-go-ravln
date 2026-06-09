# WTRP Global Frontier Ordering

GO-RAVLN treats frontier selection as a sequence optimization problem.

## Why Not Greedy?

A greedy policy may choose the nearest frontier or the highest semantic frontier at each step, causing repeated cross-room movement or oscillation. WTRP optimizes the ordering of multiple candidate frontiers.

## Objective

```text
min sum_i W_i * C_i(pi)
```

- `W_i`: semantic weight from the semantic value map.
- `C_i(pi)`: cumulative cost to reach frontier `i` under sequence `pi`.
- Cost includes path length, risk cost, and turn cost.

## Implemented Solvers

- Exact brute force for frontier count <= 8.
- Greedy insertion plus 2-opt for larger frontier sets.
- Nearest-frontier greedy is included only as a baseline for tests and diagnostics.

## API

- `Frontier`: stores id, position, semantic_weight, path_cost, risk_cost, turn_cost, visited, and metadata.
- `MotionCostModel`: computes segment cost.
- `WTRPSolver`: returns a full visit sequence.
- `WTRPGlobalOrdering`: returns the current target from the sequence.

