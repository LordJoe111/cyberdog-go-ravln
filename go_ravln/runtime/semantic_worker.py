"""Low-frequency semantic worker."""

from __future__ import annotations

import time
from typing import Optional

from go_ravln.mapping.semantic_value_map import SemanticValueMap
from go_ravln.perception.open_vocab_perception import OpenVocabPerception

from .async_state import SharedState


class SemanticWorker:
    def __init__(
        self,
        state: SharedState,
        perception: Optional[OpenVocabPerception] = None,
        semantic_map: Optional[SemanticValueMap] = None,
        rate_hz: float = 1.5,
    ) -> None:
        self.state = state
        self.perception = perception or OpenVocabPerception()
        self.semantic_map = semantic_map or SemanticValueMap()
        self.period_s = 1.0 / max(rate_hz, 1e-6)

    def tick(self) -> None:
        try:
            with self.state.lock:
                obs = self.state.latest_rgbd
                target = self.state.target_text
            if not obs or not target:
                return
            result = self.perception.infer(obs["rgb"], target)
            self.semantic_map.update_from_rgbd(
                obs["rgb"],
                obs["depth"],
                obs["pose"],
                result.semantic_score,
                obs["intrinsics"],
            )
            with self.state.lock:
                self.state.semantic_map = self.semantic_map
                self.state.last_semantic_update = time.time()
        except Exception as exc:
            self.state.set_stop(f"semantic_worker_exception:{exc}")

