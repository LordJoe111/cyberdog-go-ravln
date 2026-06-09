# CyberDog2 Setup

This project provides ROS 2 adapter boundaries for CyberDog2. It does not include Xiaomi official CyberDog source code.

## Expected Inputs

Configure these topics in `configs/cyberdog2_topics.yaml`:

- RGB image
- Depth image
- Camera info
- Odometry or pose
- IMU
- Laser scan or occupancy grid

## Output

The bridge can publish a velocity command to `cmd_vel` when real motion is explicitly enabled. Dry-run mode prints or stores command dictionaries without moving hardware.

## Build

```bash
cd ros2_ws
colcon build --symlink-install
source install/setup.bash
ros2 run cyberdog_go_ravln_bridge bridge_node
```

## Real Robot Checklist

Before setting `dry_run: false`, verify:

- Correct `cmd_vel` topic
- Emergency stop reachable and tested
- Velocity limits conservative
- Robot battery healthy
- Floor clear and non-slippery
- Localization stable
- Obstacle sensing available
- Human supervisor present

