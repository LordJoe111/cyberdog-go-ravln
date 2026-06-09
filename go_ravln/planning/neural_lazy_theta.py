"""Neural Lazy-Theta* risk-aware planner."""

from __future__ import annotations

import heapq
import math
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Tuple

import numpy as np

from .risk_aware_los import RiskAwareLOS
from .risk_maps import RiskMaps


GridCell = Tuple[int, int]


@dataclass
class PlanningResult:
    path: List[GridCell]
    diagnostics: Dict[str, object] = field(default_factory=dict)
    failure_reason: Optional[str] = None
    stop_reason: Optional[str] = None

    @property
    def ok(self) -> bool:
        return bool(self.path) and self.failure_reason is None


class NeuralLazyThetaStar:
    def __init__(
        self,
        los_checker: Optional[RiskAwareLOS] = None,
        lambda_risk: float = 2.0,
        lambda_turn: float = 0.3,
        max_expansions: int = 20000,
        allow_diagonal: bool = True,
    ) -> None:
        self.los_checker = los_checker or RiskAwareLOS()
        self.lambda_risk = lambda_risk
        self.lambda_turn = lambda_turn
        self.max_expansions = max_expansions
        self.allow_diagonal = allow_diagonal

    def plan(
        self,
        start: Iterable[int],
        goal: Iterable[int],
        occupancy: np.ndarray,
        risk_maps: Optional[RiskMaps] = None,
    ) -> PlanningResult:
        try:
            return self._plan_impl(start, goal, occupancy, risk_maps)
        except Exception as exc:
            return PlanningResult(
                path=[],
                failure_reason="planner_exception",
                stop_reason=f"stop_due_to_exception:{exc}",
            )

    def _plan_impl(
        self,
        start: Iterable[int],
        goal: Iterable[int],
        occupancy: np.ndarray,
        risk_maps: Optional[RiskMaps],
    ) -> PlanningResult:
        occ = np.asarray(occupancy, dtype=np.float32)
        maps = risk_maps or RiskMaps.safe_defaults(occ)
        start_cell = tuple(int(v) for v in start)
        goal_cell = tuple(int(v) for v in goal)
        if not self._in_bounds(start_cell, occ.shape) or not self._in_bounds(goal_cell, occ.shape):
            return PlanningResult([], failure_reason="start_or_goal_out_of_bounds", stop_reason="invalid_goal")
        if occ[start_cell] >= self.los_checker.occupancy_threshold or occ[goal_cell] >= self.los_checker.occupancy_threshold:
            return PlanningResult([], failure_reason="start_or_goal_occupied", stop_reason="invalid_goal")

        g_score: Dict[GridCell, float] = {start_cell: 0.0}
        parent: Dict[GridCell, GridCell] = {start_cell: start_cell}
        open_heap: List[Tuple[float, GridCell]] = [(self._heuristic(start_cell, goal_cell), start_cell)]
        closed = set()
        expansions = 0

        while open_heap and expansions < self.max_expansions:
            _, current = heapq.heappop(open_heap)
            if current in closed:
                continue
            if current == goal_cell:
                return PlanningResult(
                    path=self._reconstruct(parent, current),
                    diagnostics={"expansions": expansions, "closed": len(closed)},
                )
            closed.add(current)
            expansions += 1

            for neighbor in self._neighbors(current, occ.shape):
                if neighbor in closed or occ[neighbor] >= self.los_checker.occupancy_threshold:
                    continue
                candidate_parent = current
                candidate_cost = g_score[current] + self._edge_cost(
                    current,
                    neighbor,
                    current,
                    occ,
                    maps,
                )
                current_parent = parent.get(current, current)
                if current_parent != current:
                    los = self.los_checker.check(
                        current_parent,
                        neighbor,
                        occ,
                        maps.safety_mu,
                        maps.safety_sigma,
                    )
                    if los.accepted:
                        theta_cost = g_score[current_parent] + self._edge_cost(
                            current_parent,
                            neighbor,
                            current,
                            occ,
                            maps,
                        )
                        if theta_cost < candidate_cost:
                            candidate_parent = current_parent
                            candidate_cost = theta_cost
                if candidate_cost + 1e-9 < g_score.get(neighbor, math.inf):
                    parent[neighbor] = candidate_parent
                    g_score[neighbor] = candidate_cost
                    f_score = candidate_cost + self._heuristic(neighbor, goal_cell)
                    heapq.heappush(open_heap, (f_score, neighbor))

        reason = "max_expansions" if expansions >= self.max_expansions else "no_path"
        return PlanningResult(
            path=[],
            diagnostics={"expansions": expansions, "closed": len(closed)},
            failure_reason=reason,
            stop_reason="planning_failed",
        )

    def _edge_cost(
        self,
        a: GridCell,
        b: GridCell,
        previous: GridCell,
        occupancy: np.ndarray,
        maps: RiskMaps,
    ) -> float:
        los = self.los_checker.check(a, b, occupancy, maps.safety_mu, maps.safety_sigma)
        if not los.accepted:
            return math.inf
        length = self._heuristic(a, b)
        guide = float(maps.guide_cost[b])
        risk_penalty = max(0.0, self.los_checker.safety_threshold - los.min_conservative_safety)
        turn_penalty = self._turn_penalty(previous, a, b)
        return length + guide + self.lambda_risk * risk_penalty + self.lambda_turn * turn_penalty

    def _neighbors(self, cell: GridCell, shape: Tuple[int, int]) -> List[GridCell]:
        row, col = cell
        offsets = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        if self.allow_diagonal:
            offsets.extend([(-1, -1), (-1, 1), (1, -1), (1, 1)])
        out = []
        for dr, dc in offsets:
            nb = (row + dr, col + dc)
            if self._in_bounds(nb, shape):
                out.append(nb)
        return out

    @staticmethod
    def _in_bounds(cell: GridCell, shape: Tuple[int, int]) -> bool:
        return 0 <= cell[0] < shape[0] and 0 <= cell[1] < shape[1]

    @staticmethod
    def _heuristic(a: GridCell, b: GridCell) -> float:
        return float(math.hypot(a[0] - b[0], a[1] - b[1]))

    @staticmethod
    def _turn_penalty(previous: GridCell, current: GridCell, nxt: GridCell) -> float:
        v1 = np.asarray([current[0] - previous[0], current[1] - previous[1]], dtype=np.float32)
        v2 = np.asarray([nxt[0] - current[0], nxt[1] - current[1]], dtype=np.float32)
        if np.linalg.norm(v1) < 1e-6 or np.linalg.norm(v2) < 1e-6:
            return 0.0
        cosang = float(np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-8))
        return float(math.acos(max(-1.0, min(1.0, cosang))))

    @staticmethod
    def _reconstruct(parent: Dict[GridCell, GridCell], current: GridCell) -> List[GridCell]:
        path = [current]
        while parent[current] != current:
            current = parent[current]
            path.append(current)
        path.reverse()
        return path

