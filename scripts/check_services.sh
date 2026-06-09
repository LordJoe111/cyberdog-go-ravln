#!/usr/bin/env bash
set -euo pipefail
python - <<'PY'
from pathlib import Path
required = [
    "configs/system.yaml",
    "configs/safety.yaml",
    "go_ravln/perception/clip_encoder.py",
    "go_ravln/wtrp/solver.py",
    "go_ravln/planning/neural_lazy_theta.py",
]
missing = [p for p in required if not Path(p).exists()]
if missing:
    raise SystemExit("Missing files: " + ", ".join(missing))
print("GO-RAVLN service files present.")
PY

