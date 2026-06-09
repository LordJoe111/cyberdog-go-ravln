"""ROS 2 bridge entrypoint.

This wrapper keeps vendor-specific CyberDog2 code out of the repository. Real
motion must be enabled through configuration and should be validated in simulation
first.
"""

from __future__ import annotations

import os


def main() -> None:
    dry_run = os.environ.get("GO_RAVLN_DRY_RUN", "true").lower() != "false"
    print(f"cyberdog_go_ravln_bridge starting; dry_run={dry_run}")
    if dry_run:
        print("Dry-run mode: cmd_vel will not be published.")
    else:
        print("Real cmd_vel publishing requested. Verify safety configuration.")


if __name__ == "__main__":
    main()

