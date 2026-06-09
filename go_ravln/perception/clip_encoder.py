"""CLIP ViT-B/32 interface with a deterministic fallback.

The real route in the GO-RAVLN paper uses CLIP ViT-B/32 for image-text semantic
similarity. This module keeps that interface stable. If `open_clip` is not
installed or weights are unavailable, a deterministic mock embedding is used so
the rest of the stack remains testable and safe in dry-run mode.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Any, Optional

import numpy as np


@dataclass
class CLIPEncoderConfig:
    backend: str = "mock"
    model_name: str = "ViT-B-32"
    pretrained: str = "openai"
    device: str = "auto"
    embedding_dim: int = 512


class CLIPEncoder:
    """Image/text encoder exposing the CLIP-style similarity interface."""

    def __init__(self, config: Optional[CLIPEncoderConfig] = None, **kwargs: Any) -> None:
        if config is None:
            config = CLIPEncoderConfig(**kwargs)
        self.config = config
        self.backend = config.backend
        self._model = None
        self._preprocess = None
        self._tokenizer = None
        self._torch = None

        if self.backend == "open_clip":
            self._try_load_open_clip()
        elif self.backend not in {"mock", "fallback"}:
            raise ValueError(f"Unknown CLIP backend: {self.backend}")

    @property
    def is_real_model(self) -> bool:
        return self._model is not None

    def _try_load_open_clip(self) -> None:
        try:
            import open_clip  # type: ignore
            import torch  # type: ignore

            device = "cuda" if self.config.device == "auto" and torch.cuda.is_available() else self.config.device
            if device == "auto":
                device = "cpu"
            model, _, preprocess = open_clip.create_model_and_transforms(
                self.config.model_name,
                pretrained=self.config.pretrained,
                device=device,
            )
            self._model = model.eval()
            self._preprocess = preprocess
            self._tokenizer = open_clip.get_tokenizer(self.config.model_name)
            self._torch = torch
            self._device = device
        except Exception:
            self.backend = "mock"
            self._model = None

    def encode_image(self, image: np.ndarray) -> np.ndarray:
        """Return a normalized image embedding."""
        if self._model is not None:
            return self._encode_image_real(image)
        return self._encode_image_mock(image)

    def encode_text(self, text: str) -> np.ndarray:
        """Return a normalized text embedding."""
        if self._model is not None:
            return self._encode_text_real(text)
        return self._hash_embedding(text)

    def compute_similarity(self, image: np.ndarray, text: str) -> float:
        """Compute cosine similarity between image and text embeddings."""
        image_emb = self.encode_image(image)
        text_emb = self.encode_text(text)
        denom = np.linalg.norm(image_emb) * np.linalg.norm(text_emb) + 1e-8
        return float(np.dot(image_emb, text_emb) / denom)

    def _encode_image_real(self, image: np.ndarray) -> np.ndarray:
        from PIL import Image  # type: ignore

        torch = self._torch
        assert torch is not None
        pil_image = Image.fromarray(np.asarray(image).astype(np.uint8))
        tensor = self._preprocess(pil_image).unsqueeze(0).to(self._device)
        with torch.inference_mode():
            embedding = self._model.encode_image(tensor)
            embedding = embedding / embedding.norm(dim=-1, keepdim=True)
        return embedding.detach().cpu().numpy()[0].astype(np.float32)

    def _encode_text_real(self, text: str) -> np.ndarray:
        torch = self._torch
        assert torch is not None
        tokens = self._tokenizer([text]).to(self._device)
        with torch.inference_mode():
            embedding = self._model.encode_text(tokens)
            embedding = embedding / embedding.norm(dim=-1, keepdim=True)
        return embedding.detach().cpu().numpy()[0].astype(np.float32)

    def _encode_image_mock(self, image: np.ndarray) -> np.ndarray:
        arr = np.asarray(image, dtype=np.float32)
        if arr.size == 0:
            return self._hash_embedding("empty-image")
        stats = [
            float(arr.mean()),
            float(arr.std()),
            float(arr.min()),
            float(arr.max()),
        ]
        if arr.ndim == 3:
            stats.extend([float(arr[..., c].mean()) for c in range(min(arr.shape[2], 3))])
        key = "image:" + ",".join(f"{v:.4f}" for v in stats)
        return self._hash_embedding(key)

    def _hash_embedding(self, text: str) -> np.ndarray:
        values = []
        seed = text.encode("utf-8")
        counter = 0
        while len(values) < self.config.embedding_dim:
            digest = hashlib.sha256(seed + counter.to_bytes(4, "little")).digest()
            values.extend(digest)
            counter += 1
        arr = np.asarray(values[: self.config.embedding_dim], dtype=np.float32)
        arr = (arr / 255.0) * 2.0 - 1.0
        norm = np.linalg.norm(arr) + 1e-8
        return arr / norm

