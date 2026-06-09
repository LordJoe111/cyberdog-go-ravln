#!/usr/bin/env bash
set -euo pipefail
export GO_RAVLN_DRY_RUN="${GO_RAVLN_DRY_RUN:-true}"
python examples/dry_run_navigation.py

