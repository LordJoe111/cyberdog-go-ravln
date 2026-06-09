---
name: Robot setup help
about: Ask for help configuring CyberDog2 or ROS 2 topics
title: "[Robot Setup]: "
labels: robot-setup
assignees: ""
---

## Setup Goal

What are you trying to run?

## Robot and System

- Robot model:
- ROS 2 distro:
- Computer/Jetson platform:
- Camera:
- Lidar or occupancy source:
- Running mode: dry-run / simulation / real robot

## Topic Configuration

Paste your topic names. Remove private network details.

```yaml
rgb:
depth:
odom:
imu:
scan:
occupancy_grid:
cmd_vel:
dry_run: true
```

## Safety Checks

- Emergency stop tested: yes / no
- Velocity limits confirmed: yes / no
- `dry_run=true` first tested: yes / no
- Human supervisor present for real robot test: yes / no / not applicable

## Error Output

Paste logs with credentials removed.

