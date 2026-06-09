"""CyberDog2 ROS 2 bridge node skeleton."""

from __future__ import annotations

from typing import Optional

from go_ravln.control.emergency_stop import VelocityCommand, make_stop_command
from go_ravln.control.velocity_safety_filter import VelocitySafetyFilter

from .msg_converters import velocity_to_dict, velocity_to_twist
from .topic_config import TopicConfig


class CyberDog2BridgeNode:
    """Adapter boundary for CyberDog2 ROS 2 topics.

    In dry-run mode, commands are stored and printed as dictionaries. In real mode,
    ROS 2 publishing is attempted and must be explicitly enabled by configuration.
    """

    def __init__(self, topic_config: Optional[TopicConfig] = None, dry_run: Optional[bool] = None) -> None:
        self.topic_config = topic_config or TopicConfig()
        self.dry_run = self.topic_config.dry_run if dry_run is None else dry_run
        self.safety_filter = VelocitySafetyFilter(dry_run=self.dry_run)
        self.last_command = make_stop_command("not_started")
        self._node = None
        self._publisher = None
        if not self.dry_run:
            self._init_ros()

    def _init_ros(self) -> None:
        try:
            import rclpy  # type: ignore
            from rclpy.node import Node  # type: ignore

            class NodeImpl(Node):  # type: ignore
                def __init__(self, topic: str) -> None:
                    super().__init__("cyberdog_go_ravln_bridge")
                    from geometry_msgs.msg import Twist  # type: ignore

                    self.publisher = self.create_publisher(Twist, topic, 10)

            if not rclpy.ok():
                rclpy.init()
            self._node = NodeImpl(self.topic_config.cmd_vel)
            self._publisher = self._node.publisher
        except Exception as exc:
            self.dry_run = True
            self.last_command = make_stop_command(f"ros_init_failed:{exc}")

    def publish_velocity(self, command: VelocityCommand) -> dict:
        safe_command = self.safety_filter.filter(command)
        self.last_command = safe_command
        if self.dry_run or self._publisher is None:
            return velocity_to_dict(safe_command)
        self._publisher.publish(velocity_to_twist(safe_command))
        return velocity_to_dict(safe_command)

