# Semantic Value-Confidence Map

The semantic map is a dual-channel top-down representation:

- `value_map`: semantic relevance to the target language goal.
- `confidence_map`: reliability of the observation that wrote the value.

## Inputs

- RGB image
- Depth map
- Camera pose
- CLIP text-image score
- Camera intrinsics

## View-Angle-Aware Confidence

Pixels near the optical axis receive high confidence. Pixels near the field-of-view boundary receive lower confidence. This follows the GO-RAVLN design goal of reducing noisy single-frame updates from oblique or edge-of-frame observations.

## Fusion

When current and previous observations overlap, values are fused as:

```text
new_value = (c_curr * v_curr + c_prev * v_prev) / (c_curr + c_prev + eps)
new_confidence = clamp(c_curr + c_prev, 0, c_max)
```

This is implemented in `go_ravln.mapping.confidence_map.ConfidenceMap`.

## Occlusion Filtering

Depth projection updates only valid depth pixels. Unknown or invalid depth points do not write semantic values.

## Debugging

`SemanticValueMap.export_debug_map()` returns and can save both channels as NumPy arrays for visualization or tests.

