"""High-level WTRP global ordering module."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Optional, Sequence

from go_ravln.frontier.frontier_dataclass import Frontier

from .solver import WTRPResult, WTRPSolver


@dataclass
class GlobalOrderingResult:
    visit_sequence: List[Frontier]
    current_target: Optional[Frontier]
    wtrp_result: WTRPResult


class WTRPGlobalOrdering:
    def __init__(self, solver: Optional[WTRPSolver] = None) -> None:
        self.solver = solver or WTRPSolver()

    def order(
        self,
        frontiers: Sequence[Frontier],
        start_position: Iterable[float],
        start_heading: Optional[float] = None,
    ) -> GlobalOrderingResult:
        result = self.solver.solve(frontiers, start_position, start_heading)
        current_target = result.sequence[0] if result.sequence else None
        return GlobalOrderingResult(result.sequence, current_target, result)

