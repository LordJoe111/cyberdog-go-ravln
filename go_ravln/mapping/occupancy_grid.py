"""Top-down occupancy grid used by frontier extraction and planning."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Tuple

import numpy as np


UNKNOWN = -1
FREE = 0
OCCUPIED = 1


@dataclass
class GridConfig:
    size: int = 200
    resolution: float = 0.05
    origin_xy: Tuple[float, float] | None = None


class OccupancyGrid:
    def __init__(self, config: GridConfig | None = None) -> None:
        self.config = config or GridConfig()
        self.size = self.config.size
        self.resolution = self.config.resolution
        origin = self.config.origin_xy
        if origin is None:
            half = self.size * self.resolution / 2.0
            origin = (-half, -half)
        self.origin_xy = np.asarray(origin, dtype=np.float32)
        self.grid = np.full((self.size, self.size), UNKNOWN, dtype=np.int8)

    def reset(self) -> None:
        self.grid.fill(UNKNOWN)

    def world_to_grid(self, xy: Iterable[float]) -> tuple[int, int]:
        arr = np.asarray(list(xy), dtype=np.float32)
        rc = np.floor((arr[:2] - self.origin_xy) / self.resolution).astype(np.int32)
        return int(rc[1]), int(rc[0])

    def grid_to_world(self, row_col: Iterable[int]) -> np.ndarray:
        row, col = list(row_col)
        xy = np.asarray([col + 0.5, row + 0.5], dtype=np.float32) * self.resolution + self.origin_xy
        return xy

    def in_bounds(self, row: int, col: int) -> bool:
        return 0 <= row < self.size and 0 <= col < self.size

    def mark_free(self, points_xy: np.ndarray) -> None:
        for xy in points_xy:
            row, col = self.world_to_grid(xy)
            if self.in_bounds(row, col):
                self.grid[row, col] = FREE

    def mark_occupied(self, points_xy: np.ndarray) -> None:
        for xy in points_xy:
            row, col = self.world_to_grid(xy)
            if self.in_bounds(row, col):
                self.grid[row, col] = OCCUPIED

    def as_planning_occupancy(self) -> np.ndarray:
        occ = np.zeros_like(self.grid, dtype=np.float32)
        occ[self.grid == OCCUPIED] = 1.0
        occ[self.grid == UNKNOWN] = 0.5
        return occ

