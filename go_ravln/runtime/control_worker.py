"""High-frequency control worker."""

from __future__ import annotations

import time

from go_ravln.control.mpc_interface import MPCInterface
from go_ravln.control.velocity_safety_filter import VelocitySafetyFilter

from .async_state import SharedState


class ControlWorker:
    def __init__(
        self,
        state: SharedState,
        controller: MPCInterface | None = None,
        safety_filter: VelocitySafetyFilter | None = None,
        high_level_timeout_s: float = 1.0,
    ) -> None:
        self.state = state
        self.controller = controller or MPCInterface()
        self.safety_filter = safety_filter or VelocitySafetyFilter(dry_run=True)
        self.high_level_timeout_s = high_level_timeout_s

    def tick(self) -> None:
        try:
            now = time.time()
            with self.state.lock:
                path = list(self.state.global_path)
                last_decision = self.state.last_decision_update
            if not path:
                self.state.set_stop("empty_path")
                return
            if now - last_decision > self.high_level_timeout_s:
                self.state.set_stop("high_level_timeout")
                return
            command = self.controller.track_path(path, current_cell=path[0])
            safe = self.safety_filter.filter(command)
            with self.state.lock:
                self.state.velocity_command = safe
                self.state.last_control_update = now
        except Exception as exc:
            self.state.set_stop(f"control_worker_exception:{exc}")

