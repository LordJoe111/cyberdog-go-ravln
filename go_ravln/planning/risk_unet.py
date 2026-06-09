"""Spatial attention U-Net interface for Neural Lazy-Theta* risk maps."""

from __future__ import annotations

from typing import Dict


class RiskUNet:  # pragma: no cover - torch availability differs by platform
    """PyTorch model producing guide_cost, safety_mu, and safety_sigma.

    The class is intentionally lightweight. If PyTorch is unavailable, construction
    raises an actionable error. If no checkpoint is loaded, weights remain randomly
    initialized and must be treated as `requires trained checkpoint`.
    """

    def __init__(self, input_channels: int = 7, base_channels: int = 32) -> None:
        try:
            import torch
            import torch.nn as nn
        except Exception as exc:
            raise RuntimeError("RiskUNet requires PyTorch. Install cyberdog-go-ravln[torch].") from exc

        class AttentionBlock(nn.Module):
            def __init__(self, channels: int) -> None:
                super().__init__()
                hidden = max(1, channels // 8)
                self.query = nn.Conv2d(channels, hidden, 1)
                self.key = nn.Conv2d(channels, hidden, 1)
                self.value = nn.Conv2d(channels, channels, 1)
                self.gamma = nn.Parameter(torch.zeros(1))

            def forward(self, x):  # type: ignore
                b, c, h, w = x.shape
                q = self.query(x).view(b, -1, h * w).transpose(1, 2)
                k = self.key(x).view(b, -1, h * w)
                v = self.value(x).view(b, c, h * w)
                attn = torch.softmax(q @ k, dim=-1)
                out = (v @ attn.transpose(1, 2)).view(b, c, h, w)
                return x + self.gamma * out

        class Net(nn.Module):
            def __init__(self) -> None:
                super().__init__()

                def block(cin: int, cout: int) -> nn.Sequential:
                    return nn.Sequential(
                        nn.Conv2d(cin, cout, 3, padding=1),
                        nn.BatchNorm2d(cout),
                        nn.ReLU(inplace=True),
                        nn.Conv2d(cout, cout, 3, padding=1),
                        nn.BatchNorm2d(cout),
                        nn.ReLU(inplace=True),
                    )

                c = base_channels
                self.enc1 = block(input_channels, c)
                self.enc2 = block(c, c * 2)
                self.mid = block(c * 2, c * 4)
                self.attn = AttentionBlock(c * 4)
                self.dec2 = block(c * 4 + c * 2, c * 2)
                self.dec1 = block(c * 2 + c, c)
                self.pool = nn.MaxPool2d(2)
                self.up = nn.Upsample(scale_factor=2, mode="bilinear", align_corners=False)
                self.guide_head = nn.Sequential(nn.Conv2d(c, 1, 1), nn.Softplus())
                self.mu_head = nn.Sequential(nn.Conv2d(c, 1, 1), nn.Sigmoid())
                self.sigma_head = nn.Sequential(nn.Conv2d(c, 1, 1), nn.Softplus())

            def forward(self, x):  # type: ignore
                e1 = self.enc1(x)
                e2 = self.enc2(self.pool(e1))
                mid = self.attn(self.mid(self.pool(e2)))
                d2 = self.dec2(torch.cat([self.up(mid), e2], dim=1))
                d1 = self.dec1(torch.cat([self.up(d2), e1], dim=1))
                return {
                    "guide_cost": self.guide_head(d1),
                    "safety_mu": self.mu_head(d1),
                    "safety_sigma": self.sigma_head(d1),
                }

        self.torch = torch
        self.model = Net()

    def __call__(self, x):  # type: ignore
        return self.model(x)

    def load_checkpoint(self, checkpoint_path: str, map_location: str = "cpu") -> None:
        state = self.torch.load(checkpoint_path, map_location=map_location)
        if isinstance(state, dict) and "state_dict" in state:
            state = state["state_dict"]
        self.model.load_state_dict(state)

