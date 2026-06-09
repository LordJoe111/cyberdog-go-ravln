"""Thread-safe shared state for hierarchical asynchronous runtime."""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from go_ravln.control.emergency_stop import VelocityCommand, make_stop_command


@dataclass
class SharedState:
    lock: threading.RLock = field(default_factory=threading.RLock)
    target_text: str = ""
    latest_rgbd: Optional[Dict[str, Any]] = None
    pose: Optional[Any] = None
    frontiers: List[Any] = field(default_factory=list)
    semantic_map: Any = None
    global_path: List[Tuple[int, int]] = field(default_factory=list)
    velocity_command: VelocityCommand = field(default_factory=lambda: make_stop_command("not_started"))
    last_semantic_update: float = 0.0
    last_decision_update: float = 0.0
    last_control_update: float = 0.0
    stop_reason: str = "not_started"

    def set_stop(self, reason: str) -> None:
        with self.lock:
            self.velocity_command = make_stop_command(reason)
            self.stop_reason = reason
            self.last_control_update = time.time()

