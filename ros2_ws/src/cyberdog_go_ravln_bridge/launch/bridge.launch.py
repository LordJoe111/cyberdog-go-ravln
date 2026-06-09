from launch import LaunchDescription
from launch.actions import ExecuteProcess


def generate_launch_description():
    return LaunchDescription(
        [
            ExecuteProcess(
                cmd=["ros2", "run", "cyberdog_go_ravln_bridge", "bridge_node"],
                output="screen",
            )
        ]
    )

