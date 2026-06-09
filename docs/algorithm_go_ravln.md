# GO-RAVLN Algorithm

GO-RAVLN stands for Global-Ordering Risk-Aware Visual-Language Navigation. The method combines open-vocabulary semantic mapping, global frontier sequence optimization, and risk-aware any-angle planning for quadruped robots.

## 1. Open-Vocabulary Perception

The perception module receives an RGB image and a natural-language goal. `CLIPEncoder` computes image-text semantic similarity. `YOLOWorldDetector` provides an open-vocabulary detection interface. In this repository, both real interfaces exist; deterministic fallbacks keep dry-run tests executable without weights.

## 2. Semantic Value-Confidence Mapping

RGB-D observations are projected into a top-down map using camera intrinsics and pose. The map stores semantic relevance and observation confidence as separate channels.

## 3. Frontier Extraction and Scoring

Frontiers are candidate exploration regions near the boundary between free and unknown space. `SemanticFrontierScorer` samples the semantic map around each frontier to estimate target relevance.

## 4. WTRP Global Ordering

Instead of choosing the closest or highest-value frontier greedily, GO-RAVLN formulates ordering as a Weighted Traveling Repairman Problem:

```text
min sum_i W_i * C_i(pi)
```

`W_i` is the semantic weight of frontier `i`. `C_i(pi)` is cumulative arrival cost under visit sequence `pi`, including path length, risk, and turn cost.

## 5. Neural Lazy-Theta*

The planner consumes occupancy, distance, semantic, risk, start, goal, and target-frontier features. A RiskUNet-style model outputs `guide_cost`, `safety_mu`, and `safety_sigma`. Lazy-Theta* then performs any-angle search with risk-aware line-of-sight checks.

## 6. Dry-Run-First Execution

The controller tracks the planned path through a local MPC interface and applies velocity limits. Real `cmd_vel` publishing is disabled by default.

## Status Note

This repository implements the framework and core interfaces. It does not claim to reproduce the paper's reported experimental numbers.

