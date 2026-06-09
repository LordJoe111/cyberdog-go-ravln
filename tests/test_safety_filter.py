from go_ravln.control.emergency_stop import VelocityCommand
from go_ravln.control.velocity_safety_filter import VelocityLimits, VelocitySafetyFilter


def test_safety_filter_clamps_velocity() -> None:
    safety = VelocitySafetyFilter(
        VelocityLimits(max_linear_x=0.2, max_linear_y=0.1, max_angular_z=0.5),
        dry_run=True,
    )
    command = safety.filter(VelocityCommand(linear_x=1.0, linear_y=-1.0, angular_z=2.0))

    assert command.linear_x == 0.2
    assert command.linear_y == -0.1
    assert command.angular_z == 0.5
    assert not command.stop


def test_safety_filter_exception_becomes_stop() -> None:
    safety = VelocitySafetyFilter(dry_run=True)
    command = safety.filter(None)  # type: ignore[arg-type]

    assert command.stop
    assert command.linear_x == 0.0
    assert "safety_filter_exception" in command.stop_reason

