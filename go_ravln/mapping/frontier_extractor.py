"""Frontier extraction from occupancy grids."""

from __future__ import annotations

from typing import List

import numpy as np

from go_ravln.frontier.frontier_dataclass import Frontier

from .occupancy_grid import FREE, UNKNOWN, OccupancyGrid


class FrontierExtractor:
    """Extract frontiers as free cells adjacent to unknown space."""

    def __init__(self, min_cluster_size: int = 1) -> None:
        self.min_cluster_size = min_cluster_size

    def extract(self, occupancy_grid: OccupancyGrid) -> List[Frontier]:
        grid = occupancy_grid.grid
        candidates = []
        rows, cols = grid.shape
        for row in range(1, rows - 1):
            for col in range(1, cols - 1):
                if grid[row, col] != FREE:
                    continue
                patch = grid[row - 1 : row + 2, col - 1 : col + 2]
                if np.any(patch == UNKNOWN):
                    candidates.append((row, col))
        return [
            Frontier(id=f"frontier_{idx}", position=occupancy_grid.grid_to_world(rc))
            for idx, rc in enumerate(candidates)
        ]

