"""Event-triggered/mid-frequency decision worker."""

from __future__ import annotations

import time
from typing import Optional

import numpy as np

from go_ravln.frontier.semantic_frontier_scorer import SemanticFrontierScorer
from go_ravln.planning.neural_lazy_theta import NeuralLazyThetaStar
from go_ravln.planning.risk_maps import RiskMaps
from go_ravln.wtrp.global_ordering import WTRPGlobalOrdering

from .async_state import SharedState


class DecisionWorker:
    def __init__(
        self,
        state: SharedState,
        ordering: Optional[WTRPGlobalOrdering] = None,
        planner: Optional[NeuralLazyThetaStar] = None,
    ) -> None:
        self.state = state
        self.ordering = ordering or WTRPGlobalOrdering()
        self.planner = planner or NeuralLazyThetaStar()

    def tick(self) -> None:
        try:
            with self.state.lock:
                semantic_map = self.state.semantic_map
                frontiers = list(self.state.frontiers)
            if semantic_map is None or not frontiers:
                self.state.set_stop("no_frontiers_or_semantic_map")
                return
            scored = SemanticFrontierScorer(semantic_map).score_all(frontiers)
            result = self.ordering.order(scored, start_position=(0.0, 0.0))
            if result.current_target is None:
                self.state.set_stop("wtrp_no_target")
                return

            occupancy = np.zeros_like(semantic_map.value_map, dtype=np.float32)
            start = semantic_map.world_to_grid((0.0, 0.0))
            goal = semantic_map.world_to_grid(result.current_target.xy)
            plan = self.planner.plan(start, goal, occupancy, RiskMaps.safe_defaults(occupancy))
            if not plan.ok:
                self.state.set_stop(plan.stop_reason or "planning_failed")
                return
            with self.state.lock:
                self.state.global_path = plan.path
                self.state.last_decision_update = time.time()
        except Exception as exc:
            self.state.set_stop(f"decision_worker_exception:{exc}")

