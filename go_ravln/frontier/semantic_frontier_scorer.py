"""Semantic frontier scoring from the semantic value map."""

from __future__ import annotations

from typing import Iterable, List

from .frontier_dataclass import Frontier


class SemanticFrontierScorer:
    """Assign S_sem(frontier) and convert it into WTRP weights."""

    def __init__(self, semantic_map: object, weight_floor: float = 0.01) -> None:
        self.semantic_map = semantic_map
        self.weight_floor = weight_floor

    def score(self, frontier: Frontier) -> Frontier:
        semantic_score = float(self.semantic_map.get_frontier_semantic_score(frontier))
        frontier.semantic_weight = max(semantic_score, self.weight_floor)
        frontier.metadata["semantic_score"] = semantic_score
        frontier.metadata["wtrp_weight"] = frontier.semantic_weight
        return frontier

    def score_all(self, frontiers: Iterable[Frontier]) -> List[Frontier]:
        return [self.score(frontier) for frontier in frontiers]

