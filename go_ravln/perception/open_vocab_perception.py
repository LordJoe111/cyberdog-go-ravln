"""Open-vocabulary perception fusion."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional

import numpy as np

from .clip_encoder import CLIPEncoder
from .yolo_world_detector import Detection, YOLOWorldDetector


@dataclass
class PerceptionResult:
    semantic_score: float
    detections: List[Detection]
    metadata: Dict[str, Any] = field(default_factory=dict)


class OpenVocabPerception:
    """Compute semantic score and optional open-vocabulary detections."""

    def __init__(
        self,
        clip_encoder: Optional[CLIPEncoder] = None,
        detector: Optional[YOLOWorldDetector] = None,
    ) -> None:
        self.clip_encoder = clip_encoder or CLIPEncoder()
        self.detector = detector or YOLOWorldDetector()

    def infer(
        self,
        rgb: np.ndarray,
        target_text: str,
        detections: Optional[Iterable[Detection]] = None,
    ) -> PerceptionResult:
        start = time.perf_counter()
        semantic_score = self.clip_encoder.compute_similarity(rgb, target_text)
        if detections is None:
            detection_list = self.detector.detect(rgb, [target_text])
        else:
            detection_list = list(detections)
        return PerceptionResult(
            semantic_score=semantic_score,
            detections=detection_list,
            metadata={
                "clip_backend": self.clip_encoder.backend,
                "detector_backend": self.detector.backend,
                "elapsed_ms": (time.perf_counter() - start) * 1000.0,
            },
        )

