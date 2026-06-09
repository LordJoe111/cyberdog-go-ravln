"""ROS 2 message conversion helpers."""

from __future__ import annotations

from typing import Any, Dict

from go_ravln.control.emergency_stop import VelocityCommand


def velocity_to_dict(command: VelocityCommand) -> Dict[str, Any]:
    return {
        "linear": {"x": command.linear_x, "y": command.linear_y, "z": 0.0},
        "angular": {"x": 0.0, "y": 0.0, "z": command.angular_z},
        "stop": command.stop,
        "stop_reason": command.stop_reason,
    }


def velocity_to_twist(command: VelocityCommand) -> Any:
    try:
        from geometry_msgs.msg import Twist  # type: ignore
    except Exception as exc:
        raise RuntimeError("geometry_msgs is unavailable; use dry-run dict output.") from exc
    msg = Twist()
    msg.linear.x = command.linear_x
    msg.linear.y = command.linear_y
    msg.angular.z = command.angular_z
    return msg

