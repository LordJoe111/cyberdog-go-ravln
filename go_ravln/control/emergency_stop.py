"""Emergency stop command helpers."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict


@dataclass
class VelocityCommand:
    linear_x: float = 0.0
    linear_y: float = 0.0
    angular_z: float = 0.0
    stop: bool = False
    stop_reason: str = ""
    metadata: Dict[str, object] = field(default_factory=dict)


def make_stop_command(reason: str) -> VelocityCommand:
    return VelocityCommand(0.0, 0.0, 0.0, True, reason)

