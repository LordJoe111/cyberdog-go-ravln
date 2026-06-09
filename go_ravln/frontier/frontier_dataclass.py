"""Frontier data structure used by WTRP global ordering."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable

import numpy as np


@dataclass
class Frontier:
    id: str
    position: Iterable[float]
    semantic_weight: float = 0.0
    path_cost: float = 0.0
    risk_cost: float = 0.0
    turn_cost: float = 0.0
    visited: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.position = np.asarray(self.position, dtype=np.float32)

    @property
    def xy(self) -> np.ndarray:
        return np.asarray(self.position, dtype=np.float32)[:2]

    @property
    def wtrp_weight(self) -> float:
        return max(float(self.semantic_weight), 0.0)

