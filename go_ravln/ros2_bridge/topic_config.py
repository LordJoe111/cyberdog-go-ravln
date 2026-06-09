"""CyberDog2 ROS 2 topic configuration."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict

import yaml


@dataclass
class TopicConfig:
    rgb: str = "/camera/color/image_raw"
    depth: str = "/camera/depth/image_raw"
    camera_info: str = "/camera/color/camera_info"
    odom: str = "/odom"
    imu: str = "/imu"
    scan: str = "/scan"
    occupancy_grid: str = "/map"
    cmd_vel: str = "/cmd_vel"
    semantic_value_map: str = "/go_ravln/semantic_value_map"
    global_path: str = "/go_ravln/global_path"
    dry_run: bool = True


def load_topic_config(path: str | Path) -> TopicConfig:
    data: Dict[str, Any] = yaml.safe_load(Path(path).read_text()) or {}
    topics = data.get("topics", data)
    topics["dry_run"] = bool(data.get("dry_run", topics.get("dry_run", True)))
    return TopicConfig(**{k: v for k, v in topics.items() if k in TopicConfig.__dataclass_fields__})

