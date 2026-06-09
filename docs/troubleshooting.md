# Troubleshooting

## CLIP Uses Mock Scores

The default backend is safe fallback mode. Install an OpenCLIP-compatible runtime and set the perception config to `backend: open_clip`.

## YOLO-World Returns No Detections

The default YOLO-World adapter is a mock. Install YOLO-World-S and implement the `_detect_real` wrapper behind the existing `detect(image, text_prompts)` interface.

## Planner Returns `planning_failed`

Check:

- Start and goal are inside map bounds.
- Start and goal are not occupied.
- RiskAwareLOS threshold is not too strict.
- Safety maps are valid.

## Robot Does Not Move

This is expected when `dry_run: true`. Do not disable dry-run until the safety checklist is complete.

## ROS 2 Bridge Does Not Publish

Check:

- ROS 2 environment is sourced.
- `geometry_msgs` is installed.
- Topic names match your CyberDog2 setup.
- `dry_run` is explicitly set to `false` only after validation.

## Tests Cannot Import `go_ravln`

Run from the project root or install editable mode:

```bash
pip install -e .[dev]
pytest
```

