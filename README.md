# CyberDog GO-RAVLN

Global-Ordering Risk-Aware Vision-Language Navigation for Xiaomi CyberDog2.

CyberDog GO-RAVLN implements an open-source GO-RAVLN framework for CyberDog2 and other quadruped robots. It connects natural-language goals, RGB-D semantic perception, WTRP global frontier ordering, Neural Lazy-Theta* risk-aware path planning, and ROS 2 motion execution interfaces.

This repository is not a simple VLFM bridge. It is organized around the GO-RAVLN technical route: semantic value-confidence mapping, global frontier sequence optimization, risk-aware any-angle planning, asynchronous runtime layers, and dry-run-first CyberDog2 deployment.

## Core Technical Route

- CLIP + YOLO-World lightweight open-vocabulary perception
- Semantic value-confidence dual-channel map
- View-angle-aware confidence fusion
- WTRP global frontier ordering
- Neural Lazy-Theta* risk-aware path planning
- Hierarchical asynchronous runtime
- CyberDog2 ROS 2 bridge
- Dry-run-first safety design

## Architecture

```mermaid
flowchart LR
    A["Natural Language Goal<br/>RGB-D<br/>Odometry"] --> B["CLIP / YOLO-World<br/>Perception"]
    B --> C["Semantic Value-Confidence Map"]
    C --> D["Frontier Extraction"]
    D --> E["WTRP Global Ordering"]
    E --> F["Neural Lazy-Theta*<br/>Risk-Aware Planner"]
    F --> G["Local MPC /<br/>Velocity Safety Filter"]
    G --> H["CyberDog2 ROS 2 cmd_vel<br/>or dry-run output"]
```

## Quick Start

Clone:

```bash
git clone https://github.com/LordJoe111/cyberdog-go-ravln.git
cd cyberdog-go-ravln
```

Create a Python environment:

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# Linux/macOS
source .venv/bin/activate
```

Install requirements:

```bash
pip install -r requirements.txt
pip install -e .[dev]
```

Run the dry-run demo:

```bash
python examples/dry_run_navigation.py
```

Run tests:

```bash
pytest
```

Build the ROS 2 bridge:

```bash
cd ros2_ws
colcon build --symlink-install
source install/setup.bash
```

Configure CyberDog2 topics:

```bash
cp configs/cyberdog2_topics.yaml ros2_ws/src/cyberdog_go_ravln_bridge/config/cyberdog2_topics.yaml
```

Edit topic names for your robot before any real run. Keep `dry_run: true` until the full safety checklist passes.

## Safety Notice

- Default configuration uses `dry_run=true`.
- Do not run on a real robot as your first test.
- Before real CyberDog2 operation, confirm the `cmd_vel` topic, emergency stop, velocity limits, floor condition, battery state, localization quality, obstacle sensing, and human supervision.
- This project does not guarantee real-world safety and is not responsible for hardware damage, personal injury, data loss, or failed missions.
- Real motion must be enabled explicitly with `dry_run=false`.

## What Is Not Included

- No model weights
- No HM3D / MP3D datasets
- No Xiaomi official CyberDog source code
- No trained Neural Lazy-Theta* checkpoint unless you train or download one separately
- No guarantee of real-world safety without validation

## Implementation Status

| Area | Status | Notes |
| --- | --- | --- |
| Confidence fusion | implemented | View-angle confidence and weighted fusion are implemented and tested. |
| Semantic value map | implemented | RGB-D projection and value-confidence updates are implemented. |
| Frontier scoring | implemented | Frontiers can be sampled from the semantic map. |
| WTRP solver | implemented | Exact brute force for small frontier sets; heuristic for larger sets. |
| Risk-aware LOS | implemented | Geometry and conservative safety checks are implemented and tested. |
| Neural Lazy-Theta* search | implemented | Planner returns path diagnostics or stop reason on failure. |
| Velocity safety filter | implemented | Limits velocities and converts exceptions to stop. |
| CLIP ViT-B/32 adapter | partial | Real interface exists; deterministic fallback is used without installed weights/runtime. |
| YOLO-World-S adapter | partial | Real interface exists; mock detector is default. |
| RiskUNet | partial | Architecture/interface exists; requires trained checkpoint. |
| ROS 2 CyberDog2 bridge | placeholder | Package skeleton and topic config exist; hardware validation is required. |
| Habitat experiments | planned | Dataset/evaluation integration is documented but not wired. |

## Documentation

- [Architecture](docs/architecture.md)
- [GO-RAVLN Algorithm](docs/algorithm_go_ravln.md)
- [Semantic Value Map](docs/semantic_value_map.md)
- [WTRP Global Ordering](docs/wtrp_global_ordering.md)
- [Neural Lazy-Theta*](docs/neural_lazy_theta.md)
- [CyberDog2 Setup](docs/cyberdog2_setup.md)
- [Safety Design](docs/safety_design.md)
- [Simulation and Habitat](docs/simulation_habitat.md)
- [Troubleshooting](docs/troubleshooting.md)

## Citation and Acknowledgements

This project is inspired by research directions and open ecosystems around VLFM, Habitat, CLIP, YOLO-World, Lazy-Theta*, ROS 2, and CyberDog community tooling. The repository does not claim official collaboration, certification, endorsement, or support from those projects or from Xiaomi.

If you use this project, cite it with [CITATION.cff](CITATION.cff). Cite upstream papers, datasets, and software according to their own instructions.

## License

CyberDog GO-RAVLN is released under the MIT License. Third-party dependencies, datasets, models, and robot SDKs remain governed by their own licenses.
