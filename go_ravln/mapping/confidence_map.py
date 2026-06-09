"""View-angle confidence model for semantic map fusion."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import numpy as np


@dataclass
class ConfidenceConfig:
    min_confidence: float = 0.05
    max_confidence: float = 1.0
    eps: float = 1e-6


class ConfidenceMap:
    """Computes and fuses observation confidence.

    Confidence is based on the angular deviation from the optical axis. Pixels near
    the principal point receive high confidence; pixels near the field-of-view edge
    receive lower confidence.
    """

    def __init__(self, config: ConfidenceConfig | None = None) -> None:
        self.config = config or ConfidenceConfig()

    def angle_confidence(
        self,
        image_shape: Tuple[int, int],
        fx: float,
        fy: float,
        cx: float,
        cy: float,
    ) -> np.ndarray:
        height, width = image_shape
        u = np.arange(width, dtype=np.float32)
        v = np.arange(height, dtype=np.float32)
        uu, vv = np.meshgrid(u, v)
        x_norm = (uu - cx) / max(float(fx), self.config.eps)
        y_norm = (vv - cy) / max(float(fy), self.config.eps)
        theta = np.arctan(np.sqrt(x_norm * x_norm + y_norm * y_norm))

        corners = np.asarray(
            [
                [0.0, 0.0],
                [width - 1.0, 0.0],
                [0.0, height - 1.0],
                [width - 1.0, height - 1.0],
            ],
            dtype=np.float32,
        )
        corner_x = (corners[:, 0] - cx) / max(float(fx), self.config.eps)
        corner_y = (corners[:, 1] - cy) / max(float(fy), self.config.eps)
        theta_edge = float(np.max(np.arctan(np.sqrt(corner_x * corner_x + corner_y * corner_y))))
        theta_edge = max(theta_edge, self.config.eps)

        normalized = np.clip(theta / theta_edge, 0.0, 1.0)
        confidence = np.cos(normalized * np.pi / 2.0) ** 2
        confidence = self.config.min_confidence + (
            self.config.max_confidence - self.config.min_confidence
        ) * confidence
        return confidence.astype(np.float32)

    def fuse(
        self,
        prev_value: np.ndarray,
        prev_confidence: np.ndarray,
        curr_value: np.ndarray,
        curr_confidence: np.ndarray,
    ) -> tuple[np.ndarray, np.ndarray]:
        """Fuse values using confidence-weighted averaging."""
        eps = self.config.eps
        denominator = curr_confidence + prev_confidence + eps
        new_value = (curr_confidence * curr_value + prev_confidence * prev_value) / denominator
        new_confidence = np.clip(
            curr_confidence + prev_confidence,
            0.0,
            self.config.max_confidence,
        )
        return new_value.astype(np.float32), new_confidence.astype(np.float32)

    def fuse_scalar(
        self,
        prev_value: float,
        prev_confidence: float,
        curr_value: float,
        curr_confidence: float,
    ) -> tuple[float, float]:
        value, confidence = self.fuse(
            np.asarray(prev_value, dtype=np.float32),
            np.asarray(prev_confidence, dtype=np.float32),
            np.asarray(curr_value, dtype=np.float32),
            np.asarray(curr_confidence, dtype=np.float32),
        )
        return float(value), float(confidence)

