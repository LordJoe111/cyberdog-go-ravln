"""YOLO-World-S detector interface.

The fallback detector intentionally returns no detections. This prevents dry-run
code from inventing targets while preserving the production method signature.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Sequence

import numpy as np


@dataclass
class Detection:
    label: str
    score: float
    bbox_xyxy: Sequence[float]
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class YOLOWorldConfig:
    backend: str = "mock"
    weights_path: str = ""
    confidence_threshold: float = 0.25
    device: str = "auto"


class YOLOWorldDetector:
    """Open-vocabulary detector wrapper for YOLO-World-S."""

    def __init__(self, config: Optional[YOLOWorldConfig] = None, **kwargs: Any) -> None:
        if config is None:
            config = YOLOWorldConfig(**kwargs)
        self.config = config
        self.backend = config.backend
        self._model = None
        if self.backend == "real":
            self._try_load_real_model()
        elif self.backend not in {"mock", "fallback"}:
            raise ValueError(f"Unknown YOLO-World backend: {self.backend}")

    @property
    def is_real_model(self) -> bool:
        return self._model is not None

    def detect(self, image: np.ndarray, text_prompts: Iterable[str]) -> List[Detection]:
        """Detect open-vocabulary objects in an RGB image."""
        prompts = [p for p in text_prompts if p]
        if self._model is not None:
            return self._detect_real(image, prompts)
        return self._detect_mock(image, prompts)

    def _try_load_real_model(self) -> None:
        # Keep this method narrow so projects can plug in mmyolo/ultralytics
        # YOLO-World-S without changing downstream code.
        self.backend = "mock"
        self._model = None

    def _detect_real(self, image: np.ndarray, prompts: Sequence[str]) -> List[Detection]:
        raise NotImplementedError("Install and wrap YOLO-World-S in _detect_real().")

    def _detect_mock(self, image: np.ndarray, prompts: Sequence[str]) -> List[Detection]:
        _ = image, prompts
        return []

