# Contributing

Thank you for contributing to CyberDog GO-RAVLN.

This project is safety-sensitive because changes may affect real quadruped motion. Contributions should preserve the dry-run-first design and should never bypass velocity safety filters without explicit review.

## Development Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .[dev]
pytest
```

## Contribution Types

- Algorithm modules for perception, mapping, WTRP, planning, control, and runtime.
- Tests for safety behavior, edge cases, and planning failures.
- Documentation for deployment, simulation, and troubleshooting.
- ROS 2 adapter improvements that do not copy vendor source code.

## Pull Request Expectations

- Describe whether the change can affect real robot motion.
- Keep `dry_run=true` as the default.
- Include tests for behavior changes.
- Update documentation when interfaces, safety limits, or deployment steps change.
- Do not commit model weights, datasets, robot logs, videos, `.env`, tokens, or credentials.

## Coding Style

Prefer small, explicit modules aligned with the GO-RAVLN pipeline. Keep adapter boundaries clean so CLIP, YOLO-World, ROS 2, and CyberDog-specific components can be replaced without changing core algorithms.

## Real Robot Changes

Any change to velocity output, stop behavior, ROS 2 publishing, dry-run handling, topic names, or safety limits requires careful review and must be called out in the PR.

