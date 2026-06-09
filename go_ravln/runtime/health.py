"""Runtime health checks."""

from __future__ import annotations

import time

from .async_state import SharedState


def semantic_timed_out(state: SharedState, timeout_s: float) -> bool:
    with state.lock:
        return time.time() - state.last_semantic_update > timeout_s


def decision_timed_out(state: SharedState, timeout_s: float) -> bool:
    with state.lock:
        return time.time() - state.last_decision_update > timeout_s

