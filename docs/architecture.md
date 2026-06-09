# Architecture

CyberDog GO-RAVLN uses a layered architecture designed for quadruped deployment, where slow semantic reasoning cannot block fast safety output.

## Pipeline

```mermaid
flowchart TB
    subgraph Inputs
        A["Natural language goal"]
        B["RGB-D"]
        C["Odometry / pose"]
        D["IMU / lidar / occupancy"]
    end
    subgraph Semantic["Low-frequency semantic layer, 1-2 Hz"]
        E["CLIP semantic similarity"]
        F["YOLO-World open-vocabulary detection"]
        G["Semantic value-confidence map"]
    end
    subgraph Decision["Event-triggered decision layer"]
        H["Frontier extraction"]
        I["Semantic frontier scoring"]
        J["WTRP global ordering"]
        K["Neural Lazy-Theta* planning"]
    end
    subgraph Control["High-frequency control layer, 10 Hz+"]
        L["Local MPC interface"]
        M["Velocity safety filter"]
        N["Emergency stop"]
    end
    A --> E
    B --> E
    B --> F
    B --> G
    C --> G
    D --> H
    G --> I
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    M --> N
```

## Runtime Layers

- SemanticWorker updates open-vocabulary scores and the semantic map at low frequency.
- DecisionWorker triggers WTRP ordering and risk-aware planning when frontiers, goals, maps, or paths change.
- ControlWorker runs at a higher rate and outputs a stop command when the high-level state is stale, unsafe, or missing.

## Communication Model

Workers communicate through `runtime.async_state.SharedState`. The shared state stores the target text, latest observation, frontiers, semantic map, global path, velocity command, timestamps, and stop reason.

## Safety Boundary

`control.velocity_safety_filter.VelocitySafetyFilter` is the final software boundary before ROS 2 output. Any exception, stale path, empty path, or high-level timeout must become a stop command.

