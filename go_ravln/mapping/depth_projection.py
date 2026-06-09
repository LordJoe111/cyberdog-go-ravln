"""Depth projection utilities for RGB-D semantic mapping."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import numpy as np


@dataclass
class CameraIntrinsics:
    fx: float
    fy: float
    cx: float
    cy: float
    width: int
    height: int
    min_depth: float = 0.05
    max_depth: float = 5.0


def project_depth_to_world(
    depth: np.ndarray,
    pose_camera_to_world: np.ndarray,
    intrinsics: CameraIntrinsics,
    stride: int = 4,
    confidence: Optional[np.ndarray] = None,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Project valid depth pixels into world coordinates.

    The camera convention is optical-z forward, optical-x right, optical-y down.
    For top-down navigation maps, callers typically use world x/y from the returned
    homogeneous transform.
    """
    if depth.ndim == 3:
        depth = depth[..., 0]
    depth = np.asarray(depth, dtype=np.float32)
    if depth.max(initial=0.0) <= 1.5 and intrinsics.max_depth > 1.5:
        z = depth * (intrinsics.max_depth - intrinsics.min_depth) + intrinsics.min_depth
    else:
        z = depth

    rows = np.arange(0, min(depth.shape[0], intrinsics.height), max(1, stride))
    cols = np.arange(0, min(depth.shape[1], intrinsics.width), max(1, stride))
    vv, uu = np.meshgrid(rows, cols, indexing="ij")
    zz = z[vv, uu]
    valid = (zz >= intrinsics.min_depth) & (zz <= intrinsics.max_depth) & np.isfinite(zz)

    uu = uu[valid].astype(np.float32)
    vv = vv[valid].astype(np.float32)
    zz = zz[valid].astype(np.float32)
    if len(zz) == 0:
        return np.empty((0, 3), dtype=np.float32), np.empty((0,), dtype=np.float32), np.empty((0, 2), dtype=np.int32)

    x = (uu - intrinsics.cx) * zz / intrinsics.fx
    y = (vv - intrinsics.cy) * zz / intrinsics.fy
    points_camera = np.stack([x, y, zz, np.ones_like(zz)], axis=1)
    points_world_h = (pose_camera_to_world @ points_camera.T).T
    points_world = points_world_h[:, :3] / np.maximum(points_world_h[:, 3:4], 1e-6)

    if confidence is None:
        conf = np.ones_like(zz, dtype=np.float32)
    else:
        conf = confidence[vv.astype(np.int32), uu.astype(np.int32)].astype(np.float32)
    pixels = np.stack([vv.astype(np.int32), uu.astype(np.int32)], axis=1)
    return points_world.astype(np.float32), conf, pixels

