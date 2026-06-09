"""High-level path tracking interface.

This is intentionally an adapter boundary. A real CyberDog2 MPC or gait-control
stack should be connected behind this interface without copying vendor code.
"""

from __future__ import annotations

from typing import Iterable, List, Tuple

import numpy as np

from .emergency_stop import VelocityCommand, make_stop_command


class MPCInterface:
    def __init__(self, lookahead: int = 1, nominal_speed: float = 0.15) -> None:
        self.lookahead = lookahead
        self.nominal_speed = nominal_speed

    def track_path(
        self,
        path: List[Tuple[int, int]],
        current_cell: Iterable[float],
    ) -> VelocityCommand:
        if not path:
            return make_stop_command("empty_path")
        idx = min(self.lookahead, len(path) - 1)
        target = np.asarray(path[idx], dtype=np.float32)
        current = np.asarray(list(current_cell), dtype=np.float32)
        delta = target - current[:2]
        dist = float(np.linalg.norm(delta))
        if dist < 1e-6:
            return VelocityCommand(0.0, 0.0, 0.0, False, "", {"tracking": "at_target"})
        direction = delta / dist
        return VelocityCommand(
            linear_x=float(direction[0] * self.nominal_speed),
            linear_y=float(direction[1] * self.nominal_speed),
            angular_z=0.0,
            metadata={"tracking": "path"},
        )

