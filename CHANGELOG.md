# Changelog

All notable changes to CyberDog GO-RAVLN will be documented in this file.

## [0.1.0] - 2026-06-09

### Initial GO-RAVLN framework for CyberDog2

- Added semantic value-confidence mapping interface.
- Added WTRP frontier ordering module.
- Added Neural Lazy-Theta* risk-aware planning skeleton.
- Added CyberDog2 ROS 2 bridge.
- Added dry-run-first safety filter.
- Added documentation and troubleshooting guides.

### Known Limitations

- CLIP and YOLO-World adapters use fallback behavior unless real runtimes and weights are installed.
- RiskUNet requires a trained checkpoint for real planning performance.
- ROS 2 bridge is a deployment skeleton and requires real CyberDog2 validation.
- No model weights, HM3D/MP3D datasets, or Xiaomi official CyberDog source code are included.
- No real-world safety guarantee is provided without validation.

