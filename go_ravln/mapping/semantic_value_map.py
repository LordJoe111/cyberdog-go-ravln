"""Semantic value-confidence map for GO-RAVLN."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, Optional

import numpy as np

from go_ravln.frontier.frontier_dataclass import Frontier

from .confidence_map import ConfidenceConfig, ConfidenceMap
from .depth_projection import CameraIntrinsics, project_depth_to_world


@dataclass
class SemanticMapConfig:
    size: int = 200
    resolution: float = 0.05
    confidence_max: float = 1.0
    confidence_min: float = 0.05
    update_stride: int = 4
    frontier_sample_radius_m: float = 0.4


class SemanticValueMap:
    """Maintains value_map and confidence_map as separate channels."""

    def __init__(self, config: Optional[SemanticMapConfig] = None) -> None:
        self.config = config or SemanticMapConfig()
        self.size = self.config.size
        self.resolution = self.config.resolution
        half = self.size * self.resolution / 2.0
        self.origin_xy = np.asarray([-half, -half], dtype=np.float32)
        self.value_map = np.zeros((self.size, self.size), dtype=np.float32)
        self.confidence_map = np.zeros((self.size, self.size), dtype=np.float32)
        self.confidence_model = ConfidenceMap(
            ConfidenceConfig(
                min_confidence=self.config.confidence_min,
                max_confidence=self.config.confidence_max,
            )
        )

    def reset(self) -> None:
        self.value_map.fill(0.0)
        self.confidence_map.fill(0.0)

    def update_from_rgbd(
        self,
        rgb: np.ndarray,
        depth: np.ndarray,
        pose: np.ndarray,
        text_score: float,
        camera_intrinsics: CameraIntrinsics,
    ) -> Dict[str, Any]:
        """Project a CLIP semantic score into actually observed RGB-D space."""
        _ = rgb
        confidence_image = self.confidence_model.angle_confidence(
            (camera_intrinsics.height, camera_intrinsics.width),
            camera_intrinsics.fx,
            camera_intrinsics.fy,
            camera_intrinsics.cx,
            camera_intrinsics.cy,
        )
        points_world, confidences, _pixels = project_depth_to_world(
            depth,
            pose,
            camera_intrinsics,
            stride=self.config.update_stride,
            confidence=confidence_image,
        )
        updated = 0
        for point, curr_confidence in zip(points_world, confidences):
            row, col = self.world_to_grid(point[:2])
            if not self.in_bounds(row, col):
                continue
            prev_value = self.value_map[row, col]
            prev_conf = self.confidence_map[row, col]
            new_value, new_conf = self.confidence_model.fuse_scalar(
                prev_value,
                prev_conf,
                float(text_score),
                float(curr_confidence),
            )
            self.value_map[row, col] = new_value
            self.confidence_map[row, col] = new_conf
            updated += 1
        return {
            "updated_cells": updated,
            "text_score": float(text_score),
            "valid_depth_points": int(len(points_world)),
        }

    def get_frontier_semantic_score(self, frontier: Frontier | Iterable[float]) -> float:
        if isinstance(frontier, Frontier):
            xy = frontier.position
        else:
            xy = np.asarray(list(frontier), dtype=np.float32)
        row, col = self.world_to_grid(xy)
        radius = max(1, int(round(self.config.frontier_sample_radius_m / self.resolution)))
        r0, r1 = max(0, row - radius), min(self.size, row + radius + 1)
        c0, c1 = max(0, col - radius), min(self.size, col + radius + 1)
        values = self.value_map[r0:r1, c0:c1]
        conf = self.confidence_map[r0:r1, c0:c1]
        mask = conf > 0.0
        if not np.any(mask):
            return 0.0
        return float(np.average(values[mask], weights=conf[mask]))

    def export_debug_map(self, output_dir: str | Path | None = None) -> Dict[str, np.ndarray]:
        debug = {
            "value_map": self.value_map.copy(),
            "confidence_map": self.confidence_map.copy(),
        }
        if output_dir is not None:
            out = Path(output_dir)
            out.mkdir(parents=True, exist_ok=True)
            np.save(out / "semantic_value_map.npy", debug["value_map"])
            np.save(out / "confidence_map.npy", debug["confidence_map"])
        return debug

    def world_to_grid(self, xy: Iterable[float]) -> tuple[int, int]:
        arr = np.asarray(list(xy), dtype=np.float32)
        rc = np.floor((arr[:2] - self.origin_xy) / self.resolution).astype(np.int32)
        return int(rc[1]), int(rc[0])

    def grid_to_world(self, row_col: Iterable[int]) -> np.ndarray:
        row, col = list(row_col)
        return np.asarray([col + 0.5, row + 0.5], dtype=np.float32) * self.resolution + self.origin_xy

    def in_bounds(self, row: int, col: int) -> bool:
        return 0 <= row < self.size and 0 <= col < self.size

