"""Dry-run GO-RAVLN navigation example."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from go_ravln.control.velocity_safety_filter import VelocitySafetyFilter
from go_ravln.frontier.frontier_dataclass import Frontier
from go_ravln.mapping.depth_projection import CameraIntrinsics
from go_ravln.mapping.semantic_value_map import SemanticMapConfig, SemanticValueMap
from go_ravln.planning.neural_lazy_theta import NeuralLazyThetaStar
from go_ravln.planning.risk_maps import RiskMaps
from go_ravln.wtrp.solver import WTRPSolver


def main() -> None:
    semantic_map = SemanticValueMap(SemanticMapConfig(size=64, resolution=0.1, update_stride=2))
    rgb = np.zeros((32, 32, 3), dtype=np.uint8)
    depth = np.ones((32, 32), dtype=np.float32) * 1.5
    pose = np.eye(4, dtype=np.float32)
    intrinsics = CameraIntrinsics(fx=30.0, fy=30.0, cx=16.0, cy=16.0, width=32, height=32, max_depth=3.0)
    semantic_map.update_from_rgbd(rgb, depth, pose, text_score=0.8, camera_intrinsics=intrinsics)

    frontiers = [
        Frontier("frontier_near", (2.0, 0.0), semantic_weight=1.0),
        Frontier("frontier_semantic", (0.0, 2.0), semantic_weight=10.0),
    ]
    wtrp = WTRPSolver()
    ordering = wtrp.solve(frontiers, start_position=(0.0, 0.0))
    target = ordering.sequence[0]

    occupancy = np.zeros((64, 64), dtype=np.float32)
    start = semantic_map.world_to_grid((0.0, 0.0))
    goal = semantic_map.world_to_grid(target.xy)
    planner = NeuralLazyThetaStar(max_expansions=5000)
    result = planner.plan(start, goal, occupancy, RiskMaps.safe_defaults(occupancy))

    safety_filter = VelocitySafetyFilter(dry_run=True)
    if not result.ok:
        print({"target": target.id, "path": [], "stop_reason": result.stop_reason})
        return

    from go_ravln.control.mpc_interface import MPCInterface

    raw_cmd = MPCInterface().track_path(result.path, current_cell=result.path[0])
    safe_cmd = safety_filter.filter(raw_cmd)
    print(
        {
            "dry_run": True,
            "wtrp_method": ordering.method,
            "visit_sequence": [f.id for f in ordering.sequence],
            "target": target.id,
            "path_length": len(result.path),
            "velocity_command": safe_cmd,
        }
    )


if __name__ == "__main__":
    main()
