# Safety Design

CyberDog GO-RAVLN is dry-run-first.

## Defaults

- `dry_run: true`
- No real `cmd_vel` by default
- Velocity limits enabled
- Empty path becomes stop
- Exception becomes stop
- Stale high-level state becomes stop

## Velocity Limits

`VelocitySafetyFilter` clamps:

- `linear_x`
- `linear_y`
- `angular_z`

The default lateral velocity is zero because many quadruped deployments should avoid unvalidated side motion.

## Stop Conditions

The runtime should stop on:

- Perception service failure
- Planner failure
- Empty or stale path
- High risk along the path
- ROS 2 bridge failure
- Any unexpected exception

## Real-World Disclaimer

This repository cannot guarantee safety on real hardware. The user is responsible for validation, supervision, and compliance with local safety rules.

