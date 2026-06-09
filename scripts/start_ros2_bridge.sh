#!/usr/bin/env bash
set -euo pipefail
export GO_RAVLN_DRY_RUN="${GO_RAVLN_DRY_RUN:-true}"
ros2 run cyberdog_go_ravln_bridge bridge_node

