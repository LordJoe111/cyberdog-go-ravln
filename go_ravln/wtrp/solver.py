"""Weighted Traveling Repairman Problem solver."""

from __future__ import annotations

import itertools
import math
from dataclasses import dataclass, field
from typing import Iterable, List, Optional, Sequence

import numpy as np

from go_ravln.frontier.frontier_dataclass import Frontier

from .cost_model import MotionCostModel


@dataclass
class WTRPResult:
    sequence: List[Frontier]
    objective: float
    method: str
    diagnostics: dict = field(default_factory=dict)


class WTRPSolver:
    """Global frontier ordering, not single-step greedy frontier selection."""

    def __init__(
        self,
        cost_model: Optional[MotionCostModel] = None,
        exact_max_frontiers: int = 8,
    ) -> None:
        self.cost_model = cost_model or MotionCostModel()
        self.exact_max_frontiers = exact_max_frontiers

    def solve(
        self,
        frontiers: Sequence[Frontier],
        start_position: Iterable[float],
        start_heading: Optional[float] = None,
    ) -> WTRPResult:
        candidates = [f for f in frontiers if not f.visited]
        if len(candidates) == 0:
            return WTRPResult([], 0.0, "empty")
        if len(candidates) <= self.exact_max_frontiers:
            return self.solve_exact(candidates, start_position, start_heading)
        return self.solve_heuristic(candidates, start_position, start_heading)

    def solve_exact(
        self,
        frontiers: Sequence[Frontier],
        start_position: Iterable[float],
        start_heading: Optional[float] = None,
    ) -> WTRPResult:
        best_sequence: List[Frontier] = []
        best_objective = math.inf
        checked = 0
        for perm in itertools.permutations(frontiers):
            checked += 1
            objective = self.objective(perm, start_position, start_heading)
            if objective < best_objective:
                best_objective = objective
                best_sequence = list(perm)
        return WTRPResult(
            sequence=best_sequence,
            objective=best_objective,
            method="exact_bruteforce",
            diagnostics={"permutations_checked": checked},
        )

    def solve_heuristic(
        self,
        frontiers: Sequence[Frontier],
        start_position: Iterable[float],
        start_heading: Optional[float] = None,
    ) -> WTRPResult:
        sequence: List[Frontier] = []
        for frontier in sorted(frontiers, key=lambda f: -f.wtrp_weight):
            best_insert = 0
            best_objective = math.inf
            for idx in range(len(sequence) + 1):
                trial = sequence[:idx] + [frontier] + sequence[idx:]
                objective = self.objective(trial, start_position, start_heading)
                if objective < best_objective:
                    best_insert = idx
                    best_objective = objective
            sequence.insert(best_insert, frontier)
        sequence = self._two_opt(sequence, start_position, start_heading)
        return WTRPResult(
            sequence=sequence,
            objective=self.objective(sequence, start_position, start_heading),
            method="greedy_insertion_2opt",
            diagnostics={"frontiers": len(frontiers)},
        )

    def solve_nearest_greedy(
        self,
        frontiers: Sequence[Frontier],
        start_position: Iterable[float],
        start_heading: Optional[float] = None,
    ) -> WTRPResult:
        """Baseline for tests and diagnostics; not the GO-RAVLN decision rule."""
        remaining = list(frontiers)
        current = np.asarray(list(start_position), dtype=np.float32)[:2]
        heading = start_heading
        sequence: List[Frontier] = []
        while remaining:
            idx = min(range(len(remaining)), key=lambda i: np.linalg.norm(remaining[i].xy - current))
            chosen = remaining.pop(idx)
            if np.linalg.norm(chosen.xy - current) > 1e-6:
                delta = chosen.xy - current
                heading = math.atan2(float(delta[1]), float(delta[0]))
            current = chosen.xy
            sequence.append(chosen)
        return WTRPResult(
            sequence=sequence,
            objective=self.objective(sequence, start_position, start_heading),
            method="nearest_greedy_baseline",
        )

    def objective(
        self,
        sequence: Sequence[Frontier],
        start_position: Iterable[float],
        start_heading: Optional[float] = None,
    ) -> float:
        current = np.asarray(list(start_position), dtype=np.float32)[:2]
        heading = start_heading
        cumulative_cost = 0.0
        objective = 0.0
        for frontier in sequence:
            segment_cost = self.cost_model.pair_cost(current, frontier, heading)
            cumulative_cost += segment_cost
            objective += frontier.wtrp_weight * cumulative_cost
            delta = frontier.xy - current
            if np.linalg.norm(delta) > 1e-6:
                heading = math.atan2(float(delta[1]), float(delta[0]))
            current = frontier.xy
        return float(objective)

    def _two_opt(
        self,
        sequence: List[Frontier],
        start_position: Iterable[float],
        start_heading: Optional[float],
    ) -> List[Frontier]:
        if len(sequence) < 4:
            return sequence
        best = sequence[:]
        best_obj = self.objective(best, start_position, start_heading)
        improved = True
        while improved:
            improved = False
            for i in range(len(best) - 1):
                for j in range(i + 2, len(best) + 1):
                    trial = best[:i] + list(reversed(best[i:j])) + best[j:]
                    obj = self.objective(trial, start_position, start_heading)
                    if obj + 1e-9 < best_obj:
                        best, best_obj = trial, obj
                        improved = True
        return best

