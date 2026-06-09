"""Velocity limiting and fail-safe conversion."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .emergency_stop import VelocityCommand, make_stop_command


@dataclass
class VelocityLimits:
    max_linear_x: float = 0.25
    max_linear_y: float = 0.0
    max_angular_z: float = 0.6


class VelocitySafetyFilter:
    def __init__(self, limits: VelocityLimits | None = None, dry_run: bool = True) -> None:
        self.limits = limits or VelocityLimits()
        self.dry_run = dry_run

    def filter(self, command: VelocityCommand) -> VelocityCommand:
        try:
            if command.stop:
                return make_stop_command(command.stop_reason or "stop_requested")
            return VelocityCommand(
                linear_x=float(np.clip(command.linear_x, -self.limits.max_linear_x, self.limits.max_linear_x)),
                linear_y=float(np.clip(command.linear_y, -self.limits.max_linear_y, self.limits.max_linear_y)),
                angular_z=float(np.clip(command.angular_z, -self.limits.max_angular_z, self.limits.max_angular_z)),
                stop=False,
                stop_reason="",
                metadata={**command.metadata, "dry_run": self.dry_run, "safety_filtered": True},
            )
        except Exception as exc:
            return make_stop_command(f"safety_filter_exception:{exc}")

