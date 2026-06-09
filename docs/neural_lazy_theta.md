# Neural Lazy-Theta*

Neural Lazy-Theta* combines learned risk maps with any-angle search.

## Planning Features

The intended feature tensor contains at least:

- occupancy grid
- distance field
- semantic value map
- risk prior
- start map
- goal map
- WTRP target frontier map

## RiskUNet Outputs

`RiskUNet` exposes the required output interface:

- `guide_cost`
- `safety_mu`
- `safety_sigma`

The current network is usable as a PyTorch architecture but requires a trained checkpoint for real performance.

## Risk-Aware LOS

RiskAwareLOS first checks geometric occupancy. It then samples along the segment and computes conservative safety:

```text
conservative_safety = safety_mu - uncertainty_weight * safety_sigma
```

If any sampled point falls below the safety threshold, the line segment is rejected even if no obstacle blocks it.

## Failure Behavior

Planning failure returns an empty path with `failure_reason` and `stop_reason`. The planner must not output a risky fallback path.

